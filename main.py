from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from src.predict import predict_email

import os
import secrets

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
    update_category,
    delete_email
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

load_dotenv()

session_secret = os.getenv("SESSION_SECRET")

if not session_secret:
    raise RuntimeError("SESSION_SECRET is missing from .env")

app.add_middleware(
    SessionMiddleware,
    secret_key=session_secret,
    same_site="lax",
    https_only=False,
    session_cookie="inboxiq_session",
    max_age=600
)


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
    code: str,
    state: str
):

    expected_state = request.session.pop("oauth_state", None)
    code_verifier = request.session.pop("code_verifier", None)

    if (
        not expected_state
        or not code_verifier
        or not secrets.compare_digest(state, expected_state)
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state or missing PKCE verifier."
        )

    try:

        exchange_authorization_code(
            code,
            state,
            code_verifier
        )

        return {
            "message": "Gmail connected successfully!",
            "status": "success"
        }

    except Exception as error:

        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=400,
            detail=f"Google authentication failed: {str(error)}"
        )



class EmailRequest(BaseModel):
    subject: str = Field(default="", max_length=1000)
    body: str = Field(default="", max_length=20000)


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
        emails = get_all_emails()

        return [
            {
                "id": email.id,
                "gmail_message_id": email.gmail_message_id,
                "sender": email.sender,
                "subject": email.subject,
                "body": email.body,
                "category": email.category,
                "received_at": email.received_at,
                "created_at": email.created_at
            }
            for email in emails
        ]

    except Exception as error:
        print("GET EMAILS ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve emails."
        )

# GET: Retrieve one email
@app.get("/emails/{email_id}")
def retrieve_email(email_id: int):

    emails = get_all_emails()

    email = next(
        (item for item in emails if item.id == email_id),
        None
    )

    if email is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found."
        )

    return {
        "id": email.id,
        "gmail_message_id": email.gmail_message_id,
        "sender": email.sender,
        "subject": email.subject,
        "body": email.body,
        "category": email.category,
        "received_at": email.received_at,
        "created_at": email.created_at
    }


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
