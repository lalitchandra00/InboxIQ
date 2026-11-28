# Email Classification API

A machine learning application that classifies emails into five categories using TF-IDF and a Linear Support Vector Classifier. The project also connects to Gmail through OAuth and stores fetched emails in PostgreSQL.

## Live API

- API: https://email-classifier-140m.onrender.com
- Documentation: https://email-classifier-140m.onrender.com/docs
- Health check: https://email-classifier-140m.onrender.com/health

## Categories

- Authentication
- Education
- Job/Internship
- Others
- Social

## Features

- Predict an email category from its subject and body.
- Authenticate with Google and fetch Gmail messages.
- Parse plain text and HTML email bodies.
- Classify Gmail messages and save them in PostgreSQL.
- Prevent duplicate Gmail messages using the Gmail message ID.
- List, update, and delete saved emails through the API.
- Serve prediction and Gmail/database operations through FastAPI.

## Technology

- Python
- FastAPI
- Uvicorn
- Pandas
- Scikit-learn
- TF-IDF
- LinearSVC
- PostgreSQL
- SQLAlchemy
- Google Gmail API
- Google OAuth 2.0 with PKCE

## Project Structure

```text
Email_Classifier/
├── data/
│   ├── emails_dataset_final.csv
│   ├── unseen_test_emails.csv
│   └── other dataset and evaluation CSV files
├── database/
│   ├── connection.py
│   ├── models.py
│   └── repository.py
├── gmail_integration/
│   ├── auth.py
│   ├── email_parser.py
│   └── fetch_emails.py
├── models/
│   ├── email_classifier.pkl
│   └── tfidf_vectorizer.pkl
├── src/
│   └── predict.py
├── tests/
├── main.py
├── pipeline.py
├── train_final_model.py
├── requirements.txt
├── TEAM_WORK_SUMMARY.md
└── README.md
```

## Model

The final model uses:

- Subject and body combined as one text value
- TF-IDF feature extraction
- 1-word and 2-word word combinations
- A maximum of 15,000 features
- Sublinear TF scaling
- A LinearSVC classifier

The final model is trained with `data/emails_dataset_final.csv`. The trained model files are stored in `models/`.

## Local Setup

### 1. Clone the project

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Email_Classifier
```

### 2. Create a virtual environment

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://username:password@host:5432/database_name
SESSION_SECRET=replace_with_a_long_random_secret
```

The PostgreSQL URL must point to a database the application can access.

### 5. Configure Gmail OAuth

Place a Google OAuth desktop client file in the project root as `credentials.json`.

The Gmail OAuth callback configured in this project is:

```text
http://localhost:8000/auth/google/callback
```

Make sure this exact callback URI is allowed in the Google OAuth client configuration.

`credentials.json`, `token.json`, and `.env` are ignored by Git. Never commit them or send their contents through normal chat.

## Run the API

```bash
uvicorn main:app --reload
```

Open:

- API root: http://127.0.0.1:8000
- Interactive documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Show API status and supported categories |
| GET | `/health` | Check API health |
| POST | `/predict` | Classify an email |
| GET | `/auth/google` | Start Gmail OAuth login |
| GET | `/auth/google/callback` | Complete Gmail OAuth login |
| POST | `/emails/sync` | Fetch, classify, and save Gmail messages |
| GET | `/emails` | List saved emails |
| GET | `/emails/{email_id}` | Retrieve one saved email |
| PATCH | `/emails/{email_id}` | Change an email category |
| DELETE | `/emails/{email_id}` | Delete a saved email |

## Predict an Email

Request:

```http
POST /predict
Content-Type: application/json
```

```json
{
  "subject": "Python Developer Internship",
  "body": "We are hiring Python developer interns. Submit your resume before the deadline."
}
```

Response:

```json
{
  "category": "Job/Internship"
}
```

The subject and body cannot both be empty.

## Gmail and Database Flow

1. Visit `/auth/google` to start Google login.
2. After login, the access and refresh credentials are saved in `token.json`.
3. Call `/emails/sync` or run `pipeline.py`.
4. The pipeline fetches Gmail messages.
5. The parser extracts sender, subject, body, and received date.
6. The classifier predicts a category.
7. The email is saved in PostgreSQL.
8. Duplicate Gmail message IDs are skipped.

To run the pipeline directly:

```bash
python pipeline.py
```

The database model stores:

- Gmail message ID
- Sender
- Subject
- Body
- Predicted or manually updated category
- Received date
- Created date

## Train the Model

To retrain the final model:

```bash
python train_final_model.py
```

This reloads `data/emails_dataset_final.csv`, trains TF-IDF and LinearSVC, and replaces:

- `models/email_classifier.pkl`
- `models/tfidf_vectorizer.pkl`

Do not retrain unless the training dataset or training behavior has changed.

## Evaluation and Tests

Model evaluation scripts include:

- `evaluate_model.py`
- `evaluate_v2.py`
- `group_evaluation.py`
- `compare_models.py`
- `inspect_errors.py`
- `inspect_final_errors.py`

The project tests Gmail parsing, model classification, and database operations in `tests/`.

For a detailed explanation of work already completed, see [TEAM_WORK_SUMMARY.md](TEAM_WORK_SUMMARY.md).

## Deployment

The API is deployed on Render. The Render start command is:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

For deployment, configure:

- `DATABASE_URL`
- `SESSION_SECRET`

Gmail OAuth and database credentials must be available through Render environment variables or secure deployment configuration. Do not upload `.env`, `credentials.json`, or `token.json` to the repository.

## Dataset and Accuracy Note

Several datasets are synthetic or diagnostic and may not represent real inboxes. Evaluation results should not be treated as guaranteed real-world accuracy.

Before production use:

- Test against a representative real email dataset.
- Check category-specific precision and recall.
- Review misclassified emails.
- Add hard examples for weak categories.
- Reevaluate after any model or dataset change.
