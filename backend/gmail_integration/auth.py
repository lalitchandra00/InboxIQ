
import json
import secrets

from pathlib import Path
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials


BASE_DIR = Path(__file__).resolve().parents[1]

CLIENT_SECRET_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.compose",
]

REDIRECT_URI = "http://localhost:8000/auth/google/callback"


def create_oauth_flow(state=None, code_verifier=None):

    flow = Flow.from_client_secrets_file(
        str(CLIENT_SECRET_FILE),
        scopes=SCOPES,
        state=state,
        code_verifier=code_verifier
    )

    flow.redirect_uri = REDIRECT_URI

    return flow


def get_authorization_url():

    # Generate PKCE verifier
    code_verifier = secrets.token_urlsafe(64)

    flow = create_oauth_flow(
        code_verifier=code_verifier
    )

    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        code_challenge_method="S256"
    )

    return authorization_url, state, code_verifier


def exchange_authorization_code(code, state, code_verifier):

    flow = create_oauth_flow(
        state=state,
        code_verifier=code_verifier
    )

    flow.fetch_token(code=code)

    credentials = flow.credentials

    save_credentials(credentials)

    return credentials


def save_credentials(credentials):

    token_data = {
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes
    }

    with open(TOKEN_FILE, "w") as token_file:
        json.dump(token_data, token_file, indent=4)


def get_credentials():

    if not TOKEN_FILE.exists():
        return None

    with open(TOKEN_FILE, "r") as token_file:
        token_data = json.load(token_file)

    credentials = Credentials.from_authorized_user_info(
        token_data,
        SCOPES
    )

    if credentials.expired and credentials.refresh_token:

        from google.auth.transport.requests import Request

        credentials.refresh(Request())
        save_credentials(credentials)

    return credentials
