# CareerLens on Vercel

Use the FastAPI preset with backend as the project root. Leave Build Command and Output Directory overrides OFF. Remove any custom command installing the local requirements. Use the default install command or pip install -r requirements.txt. Check for vercel.json overrides as well. Redeploy the new commit without the previous build cache.

Only backend/requirements.txt belongs in the function. Do not install the local, ML or test dependencies in Vercel. Keep EMBEDDING_MODEL unset. Configure a private JWT_SECRET (at least 32 random characters) and a dedicated DATABASE_URL using postgresql+psycopg:// with the original SSL options. Never commit these values. Keep the previous working backend/pyproject.toml if present. The backend/app/main.py path is supported with the backend root.

## Database

Run migrations once against the intended database before testing registration. Back up existing data first. From backend in a local PowerShell with the project virtual environment, the commands below use a masked prompt. Only proceed if your PostgreSQL server is reachable from your computer. Use the direct connection URL for migrations. Avoid sharing the URL or any logs containing it.

```powershell
$previous = $env:DATABASE_URL
try {
    $secretUrl = Read-Host "Direct SQLAlchemy URL" -AsSecureString
    $env:DATABASE_URL = [System.Net.NetworkCredential]::new("", $secretUrl).Password
    if ($env:DATABASE_URL -notlike 'postgresql+psycopg://*') { throw "Check the database URL prefix" }
    .\.venv\Scripts\python.exe -m alembic upgrade head
} finally {
    $env:DATABASE_URL = $previous
}
```

Verify /api/v1/health, then / and a test account with a synthetic resume. The health route alone does not check the schema. The deployed app uses the bundled snapshot under backend/app/dashboard if frontend/dist is missing. Rebuild and update this snapshot after changes to frontend source. For trusted local development use requirements-local.txt or the Windows launcher.

## Behavior and limits

The deployment uses case-insensitive dictionary matching with word boundaries instead of spaCy tokenization. Punctuation and overlapping aliases can produce different matches. The standard-library TF-IDF uses character n-grams of lengths 2–4 with smooth inverse document frequency and cosine scoring. Original component weights and evidence reporting remain. Full local installs select spaCy and scikit-learn automatically. The optional Sentence Transformer requires local ML dependencies. This is a demo. Use small, synthetic test files. The hosting provider can enforce stricter upload and execution limits than the app.
