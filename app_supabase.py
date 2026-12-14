import os, re, sqlite3
from auth_ui import render_auth
from supabase_db import (
    add_recruiter as cloud_add_recruiter,
    get_all as cloud_get_all,
    update_record as cloud_update_record,
    delete_record as cloud_delete_record,
    daily_count as cloud_daily_count
)
from datetime import date, datetime
from urllib.parse import urlparse
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
DB = "data/recruiters.db"
DAILY_TARGET = 15
STATUSES = ["To Review", "Sent", "Accepted", "Replied", "Follow-up Due", "Not a Fit"]

st.set_page_config(page_title="Recruiter Networking Assistant", page_icon="🤝", layout="wide")

def db():
    os.makedirs("data", exist_ok=True)
    con = sqlite3.connect(DB, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS recruiters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, company TEXT NOT NULL, profile_url TEXT NOT NULL UNIQUE,
        role TEXT DEFAULT '', notes TEXT DEFAULT '', status TEXT DEFAULT 'To Review',
        message TEXT DEFAULT '', created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        last_contacted TEXT DEFAULT '', follow_up_date TEXT DEFAULT ''
    )""")
    con.commit()
    return con

def normalize_url(url):
    url = (url or "").strip()
    if not url: return ""
    if not url.startswith(("http://", "https://")): url = "https://" + url
    p = urlparse(url)
    host = p.netloc.lower().replace("www.", "")
    path = re.sub(r"/+$", "", p.path)
    return f"https://{host}{path}".lower()

def add_recruiter(name, company, url, role="", notes=""):
    url = normalize_url(url)
    if "linkedin.com" not in url or not urlparse(url).path:
        return False, "Enter a valid LinkedIn profile URL."
    con = db()
    now = datetime.now().isoformat(timespec="seconds")
    try:
        con.execute("""INSERT INTO recruiters
            (name,company,profile_url,role,notes,created_at,updated_at)
            VALUES (?,?,?,?,?,?,?)""", (name.strip(), company.strip(), url, role.strip(), notes.strip(), now, now))
        con.commit()
        return True, "Recruiter added."
    except sqlite3.IntegrityError:
        return False, "Duplicate detected: this LinkedIn profile is already in your tracker."
    finally:
        con.close()

def get_all():
    con = db()
    df = pd.read_sql_query("SELECT * FROM recruiters ORDER BY updated_at DESC", con)
    con.close()
    return df

def update_record(rid, **fields):
    allowed = {"status","message","notes","follow_up_date","last_contacted"}
    fields = {k:v for k,v in fields.items() if k in allowed}
    if not fields: return
    fields["updated_at"] = datetime.now().isoformat(timespec="seconds")
    con = db()
    sql = ", ".join([f"{k}=?" for k in fields])
    con.execute(f"UPDATE recruiters SET {sql} WHERE id=?", (*fields.values(), rid))
    con.commit(); con.close()

def delete_record(rid):
    con=db(); con.execute("DELETE FROM recruiters WHERE id=?", (rid,)); con.commit(); con.close()

def ai_message(name, company, role, notes, tone):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return (f"Hi {name}, I’m a Senior Software Engineer with 4.6 years of experience "
                f"working with Java, Spring Boot, Microservices and fintech products. "
                f"I’m exploring relevant opportunities at {company}. I’d be glad to connect "
                f"and stay in touch. Thank you!")
    client = OpenAI(api_key=api_key)
    prompt = f"""Write one concise LinkedIn connection note, professional and friendly.
Candidate: Senior Software Engineer, 4.6 years experience.
Skills: Java, Spring Boot, Microservices, REST APIs, SQL, fintech backend.
Recruiter: {name}; company: {company}; role: {role}; context: {notes}.
Tone: {tone}. Do not invent shared history, job openings, achievements, or recruiter details.
Keep it under 260 characters. Return only the note."""
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.3-astra"),
        input=prompt
    )
    return response.output_text.strip()

def daily_count():
    df=get_all()
    if df.empty: return 0
    today=date.today().isoformat()
    return int((df["last_contacted"].fillna("").str.startswith(today)).sum())
supabase_client = render_auth()

if supabase_client is None:
    st.stop()

user_id = st.session_state["auth_user_id"]


def add_recruiter(name, company, url, role="", notes=""):
    return cloud_add_recruiter(
        supabase_client, user_id, name, company, url, role, notes
    )


def get_all():
    return cloud_get_all(supabase_client, user_id)


def update_record(rid, **fields):
    if fields.get("follow_up_date") == "":
        fields["follow_up_date"] = None
    return cloud_update_record(supabase_client, user_id, rid, **fields)


def delete_record(rid):
    return cloud_delete_record(supabase_client, user_id, rid)


def daily_count():
    return cloud_daily_count(supabase_client, user_id)
st.title("🤝 LinkedIn Recruiter Networking Assistant")
st.caption("Prepare thoughtful recruiter outreach, prevent duplicate profiles and track replies. Invitations are always reviewed and sent manually by you.")

df=get_all()
today_count=daily_count()
c1,c2,c3,c4=st.columns(4)
c1.metric("Recruiters tracked", len(df))
c2.metric("Sent", int((df.status=="Sent").sum()) if not df.empty else 0)
c3.metric("Accepted", int((df.status=="Accepted").sum()) if not df.empty else 0)
c4.metric("Today's outreach", f"{today_count} / {DAILY_TARGET}")

with st.sidebar:
    st.header("Your targeting profile")
    st.write("**Target:** Product-based companies")
    st.write("**Experience:** 4.6 years")
    st.write("**Role:** Senior Software Engineer / Java Backend")
    st.write("**Daily target:** 15 manual outreach actions")
    st.write("**Tone:** Professional and friendly")
    st.divider()
    st.caption("AI generation uses your own OpenAI API key if configured. Without a key, the app uses a built-in template.")

tab1,tab2,tab3,tab4=st.tabs(["Dashboard","Add recruiters","Message studio","Manage & import"])

with tab1:
    st.subheader("Networking overview")
    if df.empty:
        st.info("No recruiters yet. Add a profile or import a CSV to get started.")
    else:
        left,right=st.columns(2)
        with left:
            st.markdown("**Pipeline by status**")
            counts=df.status.value_counts().rename_axis("Status").reset_index(name="Recruiters")
            st.bar_chart(counts.set_index("Status"))
        with right:
            st.markdown("**Recent activity**")
            recent=df[["name","company","status","updated_at"]].head(8)
            st.dataframe(recent, use_container_width=True, hide_index=True)
        overdue=df[(df.follow_up_date.fillna("")!="") & (df.follow_up_date < date.today().isoformat()) & (df.status!="Replied")]
        st.markdown("**Follow-ups overdue**")
        if overdue.empty: st.success("No overdue follow-ups.")
        else: st.dataframe(overdue[["name","company","follow_up_date","status"]], use_container_width=True, hide_index=True)
    st.caption("The daily target is a planning guide, not an automated sending quota.")

with tab2:
    st.subheader("Add a recruiter")
    with st.form("add_form", clear_on_submit=True):
        a,b=st.columns(2)
        name=a.text_input("Recruiter name *")
        company=b.text_input("Company *")
        url=st.text_input("LinkedIn profile URL *", placeholder="https://www.linkedin.com/in/...")
        role=st.text_input("Recruiter role", placeholder="Talent Acquisition / Technical Recruiter")
        notes=st.text_area("Context (optional)", placeholder="Relevant team, role, job link, or notes")
        submitted=st.form_submit_button("Add recruiter", type="primary")
        if submitted:
            if not name or not company or not url: st.error("Name, company and profile URL are required.")
            else:
                ok,msg=add_recruiter(name,company,url,role,notes)
                (st.success if ok else st.warning)(msg)

with tab3:
    st.subheader("AI message studio")
    if df.empty:
        st.info("Add or import recruiters first.")
    else:
        choices={f'{r["name"]} — {r["company"]} (#{r["id"]})':r for _,r in df.iterrows()}
        selected=st.selectbox("Choose recruiter", list(choices.keys()))
        r=choices[selected]
        tone=st.selectbox("Message tone", ["Professional and friendly","Short and direct","Warm and conversational"], index=0)
        if st.button("Generate personalized connection note", type="primary"):
            try:
                msg=ai_message(r["name"],r["company"],r["role"],r["notes"],tone)
                update_record(int(r["id"]), message=msg)
                st.session_state["generated_message"]=msg
                st.session_state["generated_id"]=int(r["id"])
            except Exception as e:
                st.error(f"AI generation failed: {e}. Check your API key/model, or remove the key to use the built-in template.")
        if st.session_state.get("generated_id")==int(r["id"]):
            st.text_area("Review and copy this message", st.session_state.get("generated_message",""), height=120)
        elif r["message"]:
            st.text_area("Previously generated message", r["message"], height=120)
        st.markdown(f"[Open LinkedIn profile]({r['profile_url']})")
        st.caption("Review the profile and message. Copy it into LinkedIn and send the invitation yourself.")

with tab4:
    st.subheader("Manage recruiters")
    st.markdown("**Import CSV** — required columns: `name`, `company`, `profile_url`; optional: `role`, `notes`.")
    upload=st.file_uploader("Upload recruiter CSV", type=["csv"])
    if upload is not None and st.button("Import CSV"):
        incoming=pd.read_csv(upload).fillna("")
        required={"name","company","profile_url"}
        if not required.issubset(set(incoming.columns)):
            st.error("CSV must include name, company and profile_url columns.")
        else:
            added=duplicates=0
            for _,row in incoming.iterrows():
                ok,_=add_recruiter(str(row["name"]),str(row["company"]),str(row["profile_url"]),str(row.get("role","")),str(row.get("notes","")))
                added += int(ok); duplicates += int(not ok)
            st.success(f"Imported {added}; skipped {duplicates} invalid or duplicate profiles.")
            st.rerun()
    df=get_all()
    if not df.empty:
        st.dataframe(df[["id","name","company","role","status","profile_url","follow_up_date"]], use_container_width=True, hide_index=True)
        ids=df.id.astype(int).tolist()
        chosen=st.selectbox("Select recruiter ID to update", ids)
        selected_row=df[df.id==chosen].iloc[0]
        with st.form("update_form"):
            new_status=st.selectbox("Status", STATUSES, index=STATUSES.index(selected_row.status) if selected_row.status in STATUSES else 0)
            follow=st.date_input("Follow-up date", value=pd.to_datetime(selected_row.follow_up_date).date() if selected_row.follow_up_date else None)
            contacted=st.checkbox("Mark as contacted today", value=False)
            save=st.form_submit_button("Save changes")
            if save:
                fields={"status":new_status,"follow_up_date":follow.isoformat() if follow else ""}
                if contacted: fields["last_contacted"]=date.today().isoformat()
                update_record(int(chosen),**fields)
                st.success("Recruiter updated."); st.rerun()
        if st.button("Delete selected recruiter", type="secondary"):
            delete_record(int(chosen)); st.success("Deleted."); st.rerun()
        csv_data=df.to_csv(index=False).encode("utf-8")
        st.download_button("Download full tracker CSV", csv_data, "recruiter_tracker.csv", "text/csv")
