from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from src.predict import predict_email

import os
import re
import secrets

from pathlib import Path

from datetime import datetime, timezone
from typing import Optional
from urllib.parse import quote

from dotenv import load_dotenv
from fastapi import Request, HTTPException
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from gmail_integration.auth import (
    get_authorization_url,
    exchange_authorization_code
)

from database.repository import (
    get_all_emails,
    get_email,
    get_email_by_id,
    save_email,
    update_category,
    delete_email
)

from src.assistant import (
    run_assistant,
    summarize_email,
    generate_email_draft
)

from gmail_integration.send_email import (
    send_email as gmail_send_email,
    create_draft as gmail_create_draft
)

from pipeline import process_emails
app = FastAPI(
    title="Email Classification API",
    description="API for classifying emails into five categories.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

load_dotenv(Path(__file__).resolve().parent / ".env")

session_secret = os.getenv("SESSION_SECRET")

if not session_secret:
    raise RuntimeError("SESSION_SECRET is missing from .env")

FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173"
).rstrip("/")

app.add_middleware(
    SessionMiddleware,
    secret_key=session_secret,
    same_site="lax",
    https_only=False,
    session_cookie="inboxiq_session",
    max_age=600
)


def frontend_redirect(status, reason=None):

    url = f"{FRONTEND_URL}/?gmail={status}"

    if reason:
        url += f"&reason={quote(str(reason)[:200])}"

    return RedirectResponse(url, status_code=303)


@app.get("/auth/status")
def google_auth_status():

    from gmail_integration.auth import TOKEN_FILE
    import json

    if not TOKEN_FILE.exists():
        return {"connected": False, "email": None, "scopes": []}

    try:
        with open(TOKEN_FILE, "r") as token_file:
            token_data = json.load(token_file)

        scopes = token_data.get("scopes") or []

        from googleapiclient.discovery import build
        from gmail_integration.auth import get_credentials

        credentials = get_credentials()

        if credentials is None:
            return {"connected": False, "email": None, "scopes": scopes}

        service = build(
            "gmail",
            "v1",
            credentials=credentials,
            cache_discovery=False
        )

        profile = service.users().getProfile(userId="me").execute()

        return {
            "connected": True,
            "email": profile.get("emailAddress"),
            "scopes": scopes,
        }

    except Exception:
        return {"connected": False, "email": None, "scopes": []}


@app.get("/auth/google")
def google_login(request: Request):

    authorization_url, state, code_verifier = get_authorization_url()

    # Store OAuth information in session
    request.session["oauth_state"] = state
    request.session["code_verifier"] = code_verifier

    return RedirectResponse(authorization_url)



@app.get("/auth/google/callback")
def google_callback(
    request: Request,
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None
):

    if error:
        return frontend_redirect("error", error)

    if not code or not state:
        return frontend_redirect("error", "missing_code")

    expected_state = request.session.pop("oauth_state", None)
    code_verifier = request.session.pop("code_verifier", None)

    if (
        not expected_state
        or not code_verifier
        or not secrets.compare_digest(state, expected_state)
    ):
        return frontend_redirect("error", "session_expired")

    try:

        exchange_authorization_code(
            code,
            state,
            code_verifier
        )

        return frontend_redirect("connected")

    except Exception as error:

        import traceback
        traceback.print_exc()

        return frontend_redirect("error", str(error))



class EmailRequest(BaseModel):
    subject: str = Field(default="", max_length=1000)
    body: str = Field(default="", max_length=20000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    email_id: Optional[int] = None
    history: Optional[list[dict]] = None


class SummaryDraftRequest(BaseModel):
    instruction: str = Field(min_length=1, max_length=4000)
    reply_to_id: Optional[int] = None


class SendEmailRequest(BaseModel):
    to: str = Field(min_length=3, max_length=320)
    subject: str = Field(default="", max_length=1000)
    body: str = Field(min_length=1, max_length=20000)
    reply_to_id: Optional[int] = None


class SaveDraftRequest(BaseModel):
    to: str = Field(default="", max_length=320)
    subject: str = Field(default="", max_length=1000)
    body: str = Field(default="", max_length=20000)
    reply_to_id: Optional[int] = None


EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def is_valid_email(value):
    return bool(EMAIL_PATTERN.match((value or "").strip()))


def serialize_email(email):
    return {
        "id": email.id,
        "gmail_message_id": email.gmail_message_id,
        "sender": email.sender,
        "recipient": email.recipient,
        "direction": email.direction or "received",
        "subject": email.subject,
        "body": email.body,
        "category": email.category,
        "received_at": email.received_at,
        "created_at": email.created_at,
    }


def classify_safely(subject, body):
    try:
        return predict_email(subject or "", body or "")["category"]
    except Exception:
        return "Others"


@app.get("/")
def home():
    return {
        "message": "Email Classification API is running",
        "categories": [
            "Authentication",
            "Education",
            "Job/Internship",
            "Others",
            "Social"
        ]
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/predict")
def classify_email(email: EmailRequest):
    if not email.subject.strip() and not email.body.strip():
        raise HTTPException(
            status_code=400,
            detail="Subject and body cannot both be empty."
        )

    try:
        result = predict_email(email.subject, email.body)
        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Email classification failed."
        )



# GET: Retrieve all emails
@app.get("/emails")
def list_emails():

    try:
        return [serialize_email(email) for email in get_all_emails()]

    except Exception as error:
        print("GET EMAILS ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve emails."
        )


# POST: AI assistant chat (list, read, draft, reply, send)
@app.post("/assistant/chat")
def assistant_chat(request: ChatRequest):

    try:
        return run_assistant(
            request.message,
            email_id=request.email_id,
            history=request.history,
        )

    except Exception as error:
        print("ASSISTANT ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail=f"Assistant failed: {error}"
        )


# POST: Generate an email draft with AI
@app.post("/assistant/draft")
def assistant_draft(request: SummaryDraftRequest):

    try:
        return generate_email_draft(
            request.instruction,
            request.reply_to_id,
        )

    except Exception as error:
        print("DRAFT ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail=f"Draft generation failed: {error}"
        )


# POST: Summarize a saved email
@app.post("/emails/{email_id}/summary")
def email_summary(email_id: int):

    try:
        summary = summarize_email(email_id)

    except Exception as error:
        print("SUMMARY ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail=f"Summary failed: {error}"
        )

    if summary is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found."
        )

    return {"summary": summary}


# POST: Send an email through Gmail
@app.post("/emails/send")
def send_new_email(request: SendEmailRequest):

    if not is_valid_email(request.to):
        raise HTTPException(
            status_code=400,
            detail="Invalid recipient email address."
        )

    try:
        original = (
            get_email_by_id(request.reply_to_id)
            if request.reply_to_id else None
        )

        if request.reply_to_id and original is None:
            raise HTTPException(
                status_code=404,
                detail="Reply email not found."
            )

        sent = gmail_send_email(
            to=request.to.strip(),
            subject=request.subject,
            body=request.body,
            reply_to_gmail_id=(
                original.gmail_message_id
                if original is not None else None
            ),
        )

    except HTTPException:
        raise

    except Exception as error:
        print("SEND ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail=f"Gmail send failed: {error}"
        )

    save_email(
        gmail_message_id=sent["id"],
        sender=sent["sender"],
        recipient=request.to.strip(),
        subject=request.subject,
        body=request.body,
        category=classify_safely(request.subject, request.body),
        received_at=datetime.now(timezone.utc),
        direction="sent",
    )

    return {
        "message": "Email sent successfully.",
        "id": sent["id"],
    }


# POST: Save an email as a Gmail draft
@app.post("/emails/draft")
def save_new_draft(request: SaveDraftRequest):

    if request.to.strip() and not is_valid_email(request.to):
        raise HTTPException(
            status_code=400,
            detail="Invalid recipient email address."
        )

    try:
        original = (
            get_email_by_id(request.reply_to_id)
            if request.reply_to_id else None
        )

        if request.reply_to_id and original is None:
            raise HTTPException(
                status_code=404,
                detail="Reply email not found."
            )

        draft = gmail_create_draft(
            to=request.to.strip(),
            subject=request.subject,
            body=request.body,
            reply_to_gmail_id=(
                original.gmail_message_id
                if original is not None else None
            ),
        )

    except HTTPException:
        raise

    except Exception as error:
        print("DRAFT SAVE ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail=f"Gmail draft failed: {error}"
        )

    save_email(
        gmail_message_id=f"gmail-draft-{draft['id']}",
        sender=draft["sender"],
        recipient=request.to.strip(),
        subject=request.subject,
        body=request.body,
        category=classify_safely(request.subject, request.body),
        received_at=datetime.now(timezone.utc),
        direction="draft",
    )

    return {
        "message": "Draft saved.",
        "draft_id": draft["id"],
    }


# GET: Retrieve one email
@app.get("/emails/{email_id}")
def retrieve_email(email_id: int):

    email = get_email_by_id(email_id)

    if email is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found."
        )

    return serialize_email(email)


# POST: Synchronize Gmail emails
@app.post("/emails/sync")
def sync_emails():

    try:
        process_emails(max_results=10)

        return {
            "message": "Email synchronization completed successfully."
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Email synchronization failed."
        )


# PATCH: Update email category
class CategoryUpdate(BaseModel):
    category: str = Field(min_length=1, max_length=100)


@app.patch("/emails/{email_id}")
def change_email_category(
    email_id: int,
    data: CategoryUpdate
):

    email = get_all_emails()

    target = next(
        (item for item in email if item.id == email_id),
        None
    )

    if target is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found."
        )

    success = update_category(
        target.gmail_message_id,
        data.category
    )

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Could not update category."
        )

    return {
        "message": "Email category updated successfully."
    }


# DELETE: Delete an email
@app.delete("/emails/{email_id}")
def remove_email(email_id: int):

    emails = get_all_emails()

    target = next(
        (item for item in emails if item.id == email_id),
        None
    )

    if target is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found."
        )

    success = delete_email(target.gmail_message_id)

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Could not delete email."
        )

    return {
        "message": "Email deleted successfully."
    }
