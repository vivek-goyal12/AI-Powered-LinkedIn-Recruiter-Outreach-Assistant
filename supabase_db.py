
import pandas as pd
from datetime import date, datetime, timezone


def add_recruiter(client, user_id, name, company, url, role="", notes=""):
    from urllib.parse import urlparse

    url = (url or "").strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)
    url = f"https://{parsed.netloc.lower().replace('www.', '')}{parsed.path.rstrip('/')}".lower()

    if "linkedin.com" not in parsed.netloc.lower() or not parsed.path:
        return False, "Enter a valid LinkedIn profile URL."

    try:
        client.table("recruiters").insert({
            "user_id": user_id,
            "name": name.strip(),
            "company": company.strip(),
            "profile_url": url,
            "role": role.strip(),
            "notes": notes.strip(),
            "status": "To Review"
        }).execute()

        return True, "Recruiter added."

    except Exception as e:
        if "23505" in str(e) or "duplicate" in str(e).lower():
            return False, "This LinkedIn profile is already in your tracker."
        return False, f"Database error: {e}"


def get_all(client, user_id):
    response = (
        client.table("recruiters")
        .select("*")
        .eq("user_id", user_id)
        .order("updated_at", desc=True)
        .execute()
    )

    recruiters = response.data or []

    if not recruiters:
        return pd.DataFrame(columns=[
            "id", "name", "company", "profile_url", "role",
            "notes", "status", "message", "created_at",
            "updated_at", "last_contacted", "follow_up_date"
        ])

    history_response = (
        client.table("outreach_history")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    history = history_response.data or []
    latest = {}

    for item in history:
        recruiter_id = item["recruiter_id"]

        if recruiter_id not in latest:
            latest[recruiter_id] = item

    for recruiter in recruiters:
        item = latest.get(recruiter["id"], {})
        recruiter["message"] = item.get("message", "")
        recruiter["last_contacted"] = ""

        if item.get("status") == "Sent":
            recruiter["last_contacted"] = item.get("created_at", "")[:10]

    return pd.DataFrame(recruiters)


def update_record(client, user_id, rid, **fields):
    allowed = {
        "status",
        "message",
        "notes",
        "follow_up_date",
        "last_contacted"
    }

    fields = {k: v for k, v in fields.items() if k in allowed}

    if not fields:
        return

    current_response = (
        client.table("recruiters")
        .select("*")
        .eq("id", rid)
        .eq("user_id", user_id)
        .single()
        .execute()
    )

    current = current_response.data

    recruiter_updates = {
        k: v for k, v in fields.items()
        if k in {"status", "notes", "follow_up_date"}
    }

    if recruiter_updates:
        recruiter_updates["updated_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        client.table("recruiters").update(
            recruiter_updates
        ).eq("id", rid).eq("user_id", user_id).execute()

    history_needed = (
        "message" in fields
        or "last_contacted" in fields
        or (
            "status" in fields
            and fields["status"] != current.get("status")
        )
    )

    if history_needed:
        client.table("outreach_history").insert({
            "user_id": user_id,
            "recruiter_id": rid,
            "message": fields.get("message", ""),
            "status": fields.get("status", current.get("status", "To Review"))
        }).execute()


def delete_record(client, user_id, rid):
    client.table("follow_ups").delete().eq(
        "recruiter_id", rid
    ).eq("user_id", user_id).execute()

    client.table("outreach_history").delete().eq(
        "recruiter_id", rid
    ).eq("user_id", user_id).execute()

    client.table("recruiters").delete().eq(
        "id", rid
    ).eq("user_id", user_id).execute()


def daily_count(client, user_id):
    today = date.today().isoformat()

    response = (
        client.table("outreach_history")
        .select("id")
        .eq("user_id", user_id)
        .eq("status", "Sent")
        .gte("created_at", f"{today}T00:00:00")
        .execute()
    )

    return len(response.data or [])
