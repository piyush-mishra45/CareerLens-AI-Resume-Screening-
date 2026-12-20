# CareerLens AI

A self-hosted resume and job comparison workspace. A fresh implementation with a FastAPI API, SQLAlchemy persistence, Alembic migrations and a React dashboard. Start in a new folder separate from any older project.

## Windows PowerShell quick start

Install 64-bit Python 3.12 with its Windows launcher. Extract the ZIP fully, then open PowerShell in the folder containing Start-CareerLens.ps1. First run needs internet for Python packages. The React production build is included.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-CareerLens.ps1 -Test
```

This command applies the execution policy to the child process only. Review the script before running it. It creates backend\.venv and a local .env with a random JWT secret, installs dependencies, runs migrations and tests, then starts the app. Open http://127.0.0.1:8000 and use /docs for Swagger. Stop with Ctrl+C. Omit -Test on later starts.

1. Create an account with an email address and at least ten password characters. A page refresh clears the session. Sign in again with the same credentials.
2. Upload a text-based PDF or DOCX. Try a document containing "Python SQL Git FastAPI 2 years".
3. Click Add job, Use example, then Save job. Add a second role to see ranking. Use separate lines for required and preferred sections.
4. Open Evidence and scoring, then Practice interview. Expand the tips to check your answer. The trash buttons delete the selected documents.

## PostgreSQL

For Docker Desktop with Linux containers, start Docker first. From the extracted root run the following instead of the SQLite command.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-CareerLens.ps1 -Postgres -Test
```

The flag starts PostgreSQL 16 on localhost port 5433 with local development credentials from compose.yaml. Use the same flag on subsequent launches. Stop the database with `docker compose stop db`. SQLite and PostgreSQL store separate data. Switching does not copy records.

For an existing server, create an empty dedicated database. Run the standard quick start once, stop it, then replace DATABASE_URL in .env with your own postgresql+psycopg://USER:PASSWORD@HOST:PORT/DBNAME URL. URL-encode reserved characters in credentials. Run without -Postgres. Shell environment variables override .env.

## Manual startup and development

From the extracted project root in a fresh PowerShell window, with no .env yet, use these commands for SQLite. Keep the generated secret private.

```powershell
Set-Location backend
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-local.txt
$env:JWT_SECRET = & $py -c "import secrets; print(secrets.token_hex(32))"
$env:DATABASE_URL = "sqlite:///./career.db"
& $py -m alembic upgrade head
& $py -m alembic check
& $py -m pytest tests -v
& $py -m uvicorn app.main:app --reload
```

Frontend sources are in frontend/main.jsx and style.css. For changes use Node.js 22.12+ and run the following from the root in another terminal. The development server proxies /api to port 8000.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Run `npm.cmd run build` in frontend and restart the backend to refresh the bundled UI, or use -Rebuild on the launcher.

## Optional semantic model

From the project root after setup, stop the app and run the following.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements-ml.txt
$env:EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-CareerLens.ps1
```

The first comparison downloads model weights. You can also use a local model directory. Clear the variable with `Remove-Item Env:EMBEDDING_MODEL` and restart to restore TF-IDF. An invalid model or missing packages will fail comparisons while the setting is enabled. Use a trusted model. Embedding inputs are extracted skill names for scoring and role titles plus skills for question retrieval.

## What a score means

The weights are 40% skills, 25% skill-list similarity, 20% experience, 10% education and 5% certifications. Required and preferred skills split the skills component 80/20 when both are present. Inapplicable criteria and unknown years or education are excluded and remaining weights normalized. Weight coverage shows how much could be assessed. A high score with low coverage deserves review. No scorable criteria yields N/A. Similarity and exact coverage share evidence, so the result is a heuristic, not a probability of getting hired.

## Local use and limitations

- Use trusted files. Uploads are limited to 5 MB, PDF to 25 pages and DOCX expanded content to 25 MB. Scans need OCR. Extracted text and evidence are stored in the database unencrypted. Protect the database and use synthetic data for demos.
- spaCy PhraseMatcher uses an English vocabulary in app/services/parsing.py. It can miss synonyms, misread negation and confuse education, skill-specific experience and overall experience. Review all matches manually.
- Recommendations compare jobs you save. Interview practice ranks a curated question bank and adds prompts based on your skill gaps. It does not use a chat API or grade answers.
- Local development only. Before hosting, add TLS, rate limits, isolated file processing, managed secrets, backup and retention controls. Change demo database credentials. Do not commit .env or resume data.
