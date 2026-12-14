
import streamlit as st
from auth import signup, login, get_user_client


def render_auth():
    # Existing logged-in session
    access_token = st.session_state.get("auth_access_token")

    if access_token:
        client = get_user_client(access_token)

        st.sidebar.success(
            f"Logged in: {st.session_state.get('auth_email', '')}"
        )

        if st.sidebar.button("Logout"):
            for key in [
                "auth_access_token",
                "auth_user_id",
                "auth_email"
            ]:
                st.session_state.pop(key, None)

            st.rerun()

        return client

    st.title("LinkedIn Recruiter Assistant")
    st.subheader("Welcome! Please login or create an account.")

    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )
            login_submit = st.form_submit_button("Login")

        if login_submit:
            try:
                response = login(email.strip(), password)

                if response.session:
                    st.session_state["auth_access_token"] = (
                        response.session.access_token
                    )
                    st.session_state["auth_user_id"] = (
                        response.user.id
                    )
                    st.session_state["auth_email"] = email.strip()

                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.warning(
                        "Login session not created. Please try again."
                    )

            except Exception:
                st.error("Login failed. Please check your email and password.")

    with signup_tab:
        with st.form("signup_form"):
            full_name = st.text_input("Full Name")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input(
                "Password",
                type="password",
                key="signup_password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            signup_submit = st.form_submit_button("Create Account")

        if signup_submit:
            if not full_name.strip() or not email.strip():
                st.error("Please enter your name and email.")
            elif len(password) < 8:
                st.error("Password must be at least 8 characters.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    response = signup(
                        email.strip(),
                        password,
                        full_name.strip()
                    )

                    if response.session:
                        st.session_state["auth_access_token"] = (
                            response.session.access_token
                        )
                        st.session_state["auth_user_id"] = (
                            response.user.id
                        )
                        st.session_state["auth_email"] = email.strip()

                        st.success("Account created successfully!")
                        st.rerun()
                    else:
                        st.success(
                            "Account created! Please verify your email "
                            "before logging in."
                        )

                except Exception as e:
                    st.error(f"Signup error: {str(e)}")

    return None

