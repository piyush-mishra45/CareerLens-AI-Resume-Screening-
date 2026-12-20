import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, ForeignKey, String, Text, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
engine = create_engine(
    os.getenv("DATABASE_URL", "sqlite:///./career.db"), pool_pre_ping=True
)


def session():
    with Session(engine) as db:
        yield db


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(256))


class Document:
    id: Mapped[int] = mapped_column(primary_key=True)
    owner: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    features: Mapped[dict] = mapped_column(JSON)


class Resume(Document, Base):
    __tablename__ = "resumes"


class Job(Document, Base):
    __tablename__ = "jobs"
