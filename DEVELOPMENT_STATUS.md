# Development status · 21 December 2026

Fresh implementation under option 2. No previous project files or historical test files were available. The new tests cover the described matching behaviors.

## Delivered

- PostgreSQL via psycopg, SQLite quick start, SQLAlchemy models for users, resumes and jobs, reversible initial Alembic revision.
- JWT bearer authentication with two-hour expiry, scrypt password hashing, owner filtering and deletion.
- PDF and DOCX extraction, English spaCy phrase matching, job requirement parsing, evidence and uncertainty.
- Weighted scoring, TF-IDF default, optional Sentence Transformer integration and ranked saved jobs.
- FastAPI routes under /api/v1, React dashboard, interview question retrieval and skill-based practice prompts.
- Windows startup script, Docker Compose database and prebuilt dashboard. See README.md for commands.

## Verification in Linux with Python 3.12.16

Cumulative pytest runs passed at the database (3), authentication (4), parsing (8), scoring (16) and combined API (17) stages. Final suite passed 19 tests with one warning. The initial PostgreSQL helper encountered a Unix socket restriction. The final integration test used a temporary password-protected PostgreSQL server on loopback TCP and verified upgrade, schema check and downgrade. SQLite was used for API tests. The PostgreSQL server test needs the optional pgserver package and skips when absent. The normal Windows install excludes this test dependency.

Vite production build succeeded. Chromium smoke test against FastAPI exercised account creation, DOCX upload, adding an example role, viewing evidence and interview tips. Dashboard width checked at 1280 and 390 pixels.

## Remaining verification

Windows PowerShell and Docker Compose were not run here. The Sentence Transformer adapter was tested with a substitute encoder. Real pretrained weights were not downloaded or evaluated. The app uses TF-IDF by default. Scores are not calibrated on hiring data. This is a local development project.

## Vercel bundle update

See VERCEL.md. Tested with Python 3.12 on Linux. The full suite passed 25 tests. The lighter environment passed 20 and skipped 5 comparisons that require scikit-learn. One TestClient deprecation warning occurred. Separate HTTP checks used just the runtime dependencies and covered the dashboard, sign-up, login, PDF/DOCX, matching, rankings and interview questions. An isolated runtime dependency install measured about 58 MB before imports and 73 MB after local bytecode caching. Vercel packaging, live deployment, Windows and production database migrations were not performed.
