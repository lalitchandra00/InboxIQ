# InboxIQ

InboxIQ is a full-stack email assistant. It connects to Gmail, classifies messages, stores them in PostgreSQL, and provides AI-assisted summaries, chat, and draft generation.

## Features

- Connect a Gmail account with Google OAuth.
- Fetch, parse, classify, and store email messages.
- Predict one of five categories: Authentication, Education, Job/Internship, Others, and Social.
- Browse and manage stored emails in the web interface.
- Summarize selected emails and chat about your inbox.
- Generate email drafts and send messages or save drafts through Gmail.
- Use a React/Vite frontend with a FastAPI backend.

## Requirements

- Windows with PowerShell (commands below use PowerShell syntax)
- Python 3.12 or newer
- Node.js and npm
- PostgreSQL 15 or newer
- Google OAuth credentials for Gmail features
- A Gemini API key for AI assistant features

The project bundle may include a Python virtual environment, frontend packages, and local configuration. Environments and installed packages may not work after moving the project to another computer; see [Recreate the local environments](#recreate-the-local-environments) if needed.

## Setup

### 1. Prepare the project folder

Extract the project or clone the repository, then open PowerShell in the `backend` folder that contains `main.py`. The examples below use `D:\InboxIQ\backend`; substitute your actual project path as needed.

```powershell
Set-Location D:\InboxIQ\backend
```

Run backend commands from this folder so the application can find its configuration and OAuth files.

### 2. Configure environment variables

Create a `.env` file in the `backend` folder. Do not copy real credentials into this README or commit them to source control.

```dotenv
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/email_classifier_db
SESSION_SECRET=replace_with_a_long_random_secret
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
FRONTEND_URL=http://localhost:5173
```

If your database password contains reserved URL characters, URL-encode them in `DATABASE_URL` (for example, `@` as `%40` and `:` as `%3A`). Keep `.env`, `credentials.json`, and `token.json` private.

### 3. Create the PostgreSQL database

Create a database named `email_classifier_db` using PostgreSQL:

```powershell
psql -U postgres -c "CREATE DATABASE email_classifier_db;"
```

If `psql` is not on your `PATH`, run it using the PostgreSQL installation path, for example:

```powershell
& "C:\Program Files\PostgreSQL\17\bin\psql.exe" -U postgres -c "CREATE DATABASE email_classifier_db;"
```

Then create the application tables from the `backend` folder:

```powershell
.\.venv\Scripts\python.exe -m database.connection
```

If the included Python environment is unavailable, recreate it first (see below). The database connection settings must match your local PostgreSQL installation.

### 4. Configure Gmail OAuth

Place your Google OAuth client credentials in `credentials.json` in the `backend` folder. In the Google Cloud OAuth client configuration, add this authorized redirect URI:

```text
http://localhost:8000/auth/google/callback
```

To connect your own Gmail account, start the app and use **Connect Gmail** in the frontend. If an existing `token.json` is present, it may authorize a different account. Stop the backend and remove that token before connecting your own account; do not delete `credentials.json`.

### 5. Start the backend

In the `backend` folder, activate the included environment and run the API:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn main:app --reload --port 8000
```

If `uvicorn` is not found, run it through the environment's Python:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

The backend should be available at:

- API: http://localhost:8000
- Interactive API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- Gmail connection status: http://localhost:8000/auth/status

The health endpoint should return `{"status":"healthy"}`.

### 6. Start the frontend

Open a second PowerShell window:

```powershell
Set-Location D:\InboxIQ\frontend
npm run dev
```

Open http://localhost:5173. If frontend packages are missing or fail to start, run `npm install` in the `frontend` folder, then retry `npm run dev`.

### 7. Try the app

1. Connect Gmail from the frontend.
2. Refresh the inbox to load messages.
3. Select a message and try its AI summary.
4. Use the assistant to ask about your inbox or generate a draft.
5. Review generated recipients, subject, and body before sending or saving a draft.

For AI features, confirm that `GEMINI_API_KEY` is valid and that the configured model is available. Restart the backend after changing `.env`.

## Recreate the local environments

Use this if the included `.venv` or `node_modules` does not work on your computer.

Close the app first. From the `backend` folder, remove only the existing Python environment and recreate it:

```powershell
Set-Location D:\InboxIQ\backend
Remove-Item -Recurse -Force .venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Reinstall frontend packages:

```powershell
Set-Location D:\InboxIQ\frontend
Remove-Item -Recurse -Force node_modules
npm install
```

This replaces installed packages only; preserve your `.env`, OAuth credentials, and token files.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API status and supported categories |
| `GET` | `/health` | Health check |
| `POST` | `/predict` | Classify an email |
| `GET` | `/auth/status` | Check Gmail connection status |
| `GET` | `/auth/google` | Start Google OAuth |
| `GET` | `/auth/google/callback` | Handle the OAuth redirect |
| `POST` | `/emails/sync` | Fetch and store Gmail messages |
| `GET` | `/emails` | List stored emails |
| `GET` | `/emails/{email_id}` | Get one stored email |
| `PATCH` | `/emails/{email_id}` | Update an email category |
| `DELETE` | `/emails/{email_id}` | Delete a stored email |
| `POST` | `/emails/{email_id}/summary` | Summarize an email |
| `POST` | `/assistant/chat` | Chat with the inbox assistant |
| `POST` | `/assistant/draft` | Generate an email draft |
| `POST` | `/emails/draft` | Save a Gmail draft |
| `POST` | `/emails/send` | Send an email through Gmail |

## Project structure

```text
InboxIQ/
├── backend/           # FastAPI backend
│   ├── database/      # PostgreSQL connection, models, and repository
│   ├── gmail_integration/ # Gmail OAuth, fetching, parsing, and sending
│   ├── models/        # Trained classification model files
│   ├── src/           # Prediction and assistant logic
│   ├── tests/         # Automated tests
│   ├── main.py        # FastAPI application
│   ├── pipeline.py    # Email processing pipeline
│   └── requirements.txt # Python dependencies
├── data/              # Training and evaluation datasets
├── docs/              # Setup guides and additional documentation
├── frontend/          # React/Vite web application
├── ml/                # Model training, evaluation, and diagnostic scripts
├── README.md          # Project documentation
└── .gitignore         # Repository ignore rules
```

## Troubleshooting

- **Database connection fails:** Ensure PostgreSQL is running, the database exists, and the credentials in `DATABASE_URL` match. Check the URL-encoding of special characters.
- **`uvicorn` or Python environment errors:** Recreate `.venv` using the instructions above.
- **Vite or frontend package errors:** Run `npm install` from `frontend`, then `npm run dev`.
- **Google `redirect_uri_mismatch`:** Add `http://localhost:8000/auth/google/callback` to the OAuth client.
- **Google access blocked:** The OAuth consent screen may be in testing mode; add your account as a test user.
- **Expired or insufficient Gmail token:** Stop the backend, remove `token.json`, restart, and reconnect with the required permissions.
- **AI model or quota errors:** Check the Gemini key and model in `.env`, then restart the backend.
- **Blank page after Gmail login:** Confirm both servers are running, open the app at `http://localhost:5173`, and hard-refresh the page.
- **Port already in use:** Stop the other process using the port. If you change ports, update the frontend/backend URL configuration accordingly.

## Security

Treat the project bundle as sensitive if it contains credentials or tokens. In particular:

- `.env` can contain API keys, session secrets, and database credentials.
- `credentials.json` contains Google OAuth client information.
- `token.json` may contain a refresh token with access to a Gmail account.

Never publish these files or share them publicly. If a key or token has been exposed, revoke or rotate it with its provider. Review the Gmail account shown at `/auth/status` before using the app.

## Model and evaluation

The classifier uses TF-IDF features with a LinearSVC model. Training and evaluation scripts are in `ml/`, including `train_final_model.py`, `evaluate_model.py`, and `compare_models.py`. Run them from the project root, for example `python ml/train_final_model.py`. Evaluation data may be synthetic or diagnostic and should not be treated as a guarantee of real-world accuracy.
