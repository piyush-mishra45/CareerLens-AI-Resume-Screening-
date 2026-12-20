import os
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from app.db import User, session

app = FastAPI(title="CareerLens AI", version="1.0.0")
api = "/api/v1"
secret = os.environ.get("JWT_SECRET", "")
if len(secret) < 32:
    raise RuntimeError(
        "Set JWT_SECRET in the root .env to at least 32 random characters"
    )


@app.get(api + "/health")
def health():
    return {"status": "ok", "version": app.version}


class Login(BaseModel):
    email: str = Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=10, max_length=128)


def digest(password, salt):
    return hashlib.scrypt(
        password.encode(),
        salt=bytes.fromhex(salt),
        n=2**15,
        r=8,
        p=3,
        maxmem=64 * 1024**2,
    ).hex()


def token(user):
    now = datetime.now(timezone.utc)
    claims = {"sub": str(user.id), "iat": now, "exp": now + timedelta(hours=2)}
    return {
        "access_token": jwt.encode(claims, secret, algorithm="HS256"),
        "token_type": "bearer",
    }


@app.post(api + "/register", status_code=201)
def register(data: Login, db: Session = Depends(session)):
    salt = secrets.token_hex(16)
    user = User(
        email=data.email.lower(), password_hash=salt + ":" + digest(data.password, salt)
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered")
    return token(user)


@app.post(api + "/login")
def login(data: Login, db: Session = Depends(session)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    salt, expected = user.password_hash.split(":") if user else ("00" * 16, "")
    if not secrets.compare_digest(digest(data.password, salt), expected) or not user:
        raise HTTPException(401, "Invalid credentials")
    return token(user)


def current(
    auth: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(session),
):
    try:
        payload = jwt.decode(
            auth.credentials,
            secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "iat"]},
        )
        user = db.get(User, int(payload["sub"]))
        if user:
            return user.id
    except (jwt.InvalidTokenError, ValueError):
        pass
    raise HTTPException(401, "Invalid or expired session")


@app.get(api + "/me")
def profile(uid: int = Depends(current)):
    return {"id": uid}


from app.routes import routes

app.include_router(routes(current), prefix=api)

from fastapi.staticfiles import StaticFiles
from pathlib import Path

dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if not dist.is_dir():
    dist = Path(__file__).resolve().parent / "dashboard"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="dashboard")
