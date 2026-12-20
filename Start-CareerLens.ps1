param([switch]$Postgres, [switch]$Rebuild, [switch]$Test)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with code $LASTEXITCODE" }
}
$Python = Join-Path $PSScriptRoot "backend\.venv\Scripts\python.exe"
if (!(Test-Path $Python)) {
    if (Get-Command py.exe -ErrorAction SilentlyContinue) {
        Invoke-Checked "py.exe" @("-3.12","-m","venv","backend\.venv")
    } else {
        Invoke-Checked "python.exe" @("-m","venv","backend\.venv")
    }
}
if (!(Test-Path ".env")) {
    $Key = & $Python -c "import secrets;print(secrets.token_hex(32))"
    if (!$Key) { throw "Could not generate JWT secret" }
    $Url = "sqlite:///./career.db"
    if ($Postgres) { $Url = "postgresql+psycopg://career:career_local@localhost:5433/career" }
    @("DATABASE_URL=$Url","JWT_SECRET=$Key","EMBEDDING_MODEL=") | Set-Content -Encoding ascii .env
}
if ($Postgres) {
    $env:DATABASE_URL = "postgresql+psycopg://career:career_local@localhost:5433/career"
    Invoke-Checked "docker.exe" @("compose","up","-d","--wait","db")
}
if ($Rebuild -or !(Test-Path "frontend\dist\index.html")) {
    Push-Location frontend
    try {
        Invoke-Checked "npm.cmd" @("ci")
        Invoke-Checked "npm.cmd" @("run","build")
    } finally { Pop-Location }
}
Set-Location backend
Invoke-Checked $Python @("-m","pip","install","-r","requirements-local.txt")
Invoke-Checked $Python @("-m","alembic","upgrade","head")
if ($Test) { Invoke-Checked $Python @("-m","pytest","tests","-q") }
Write-Host "Open http://127.0.0.1:8000 after startup. Press Ctrl+C to stop."
Invoke-Checked $Python @("-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8000")
