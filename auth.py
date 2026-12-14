
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


def get_auth_client():
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def signup(email, password, full_name):
    client = get_auth_client()

    response = client.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "full_name": full_name
            }
        }
    })

    return response


def login(email, password):
    client = get_auth_client()

    response = client.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    return response


def get_user_client(access_token):
    client = get_auth_client()
    client.postgrest.auth(access_token)
    return client


def logout(client):
    client.auth.sign_out()

