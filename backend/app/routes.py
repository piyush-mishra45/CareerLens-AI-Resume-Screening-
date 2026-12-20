from fastapi import Depends, HTTPException, UploadFile, APIRouter
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import Job, Resume, session
from app.services.parsing import parse, extract
from app.services.matching_engine import match
from app.services.interview import questions


class JobInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=2, max_length=150, pattern=r"^[^\x00]+$")
    description: str = Field(min_length=5, max_length=20000, pattern=r"^[^\x00]+$")


def summary(item):
    return {"id": item.id, "title": item.title, "features": item.features}


def lookup(db, model, key, uid):
    item = db.scalar(select(model).where(model.id == key, model.owner == uid))
    if item is None:
        raise HTTPException(404, "Document not found")
    return item


def save(db, item):
    db.add(item)
    db.commit()
    return summary(item)


def routes(current):
    router = APIRouter()

    @router.post("/resumes", status_code=201)
    def upload(
        file: UploadFile, uid: int = Depends(current), db: Session = Depends(session)
    ):
        try:
            text = extract(file.filename or "", file.file.read(5 * 1024**2 + 1))
        except ValueError as exc:
            raise HTTPException(422, str(exc))
        return save(
            db,
            Resume(
                owner=uid,
                title=file.filename[:200].replace("\x00", ""),
                body=text,
                features=parse(text),
            ),
        )

    @router.post("/jobs", status_code=201)
    def create_job(
        data: JobInput, uid: int = Depends(current), db: Session = Depends(session)
    ):
        return save(
            db,
            Job(
                owner=uid,
                title=data.title,
                body=data.description,
                features=parse(data.description, True),
            ),
        )

    @router.get("/workspace")
    def workspace(uid: int = Depends(current), db: Session = Depends(session)):
        return {
            model.__tablename__: [
                summary(item)
                for item in db.scalars(
                    select(model).where(model.owner == uid).order_by(model.id.desc())
                )
            ]
            for model in (Resume, Job)
        }

    @router.delete("/documents/{kind}/{key}")
    def remove(
        kind: str, key: int, uid: int = Depends(current), db: Session = Depends(session)
    ):
        if kind not in {"resumes", "jobs"}:
            raise HTTPException(404, "Invalid document type")
        db.delete(lookup(db, Resume if kind == "resumes" else Job, key, uid))
        db.commit()
        return {"deleted": key}

    @router.get("/resumes/{rid}/match/{jid}")
    def compare(
        rid: int, jid: int, uid: int = Depends(current), db: Session = Depends(session)
    ):
        resume = lookup(db, Resume, rid, uid)
        job = lookup(db, Job, jid, uid)
        return match(resume.features, job.features)

    @router.get("/resumes/{rid}/recommendations")
    def recommend(
        rid: int, uid: int = Depends(current), db: Session = Depends(session)
    ):
        cv = lookup(db, Resume, rid, uid)
        rows = [
            dict(id=j.id, title=j.title, **match(cv.features, j.features))
            for j in db.scalars(select(Job).where(Job.owner == uid).order_by(Job.id))
        ]
        return sorted(
            rows,
            key=lambda r: (
                r["score"] is not None,
                r["score"] or 0,
                r["weight_coverage"],
            ),
            reverse=True,
        )

    @router.get("/resumes/{rid}/interview/{jid}")
    def interview(
        rid: int, jid: int, uid: int = Depends(current), db: Session = Depends(session)
    ):
        job = lookup(db, Job, jid, uid)
        cv = lookup(db, Resume, rid, uid)
        return questions(job, match(cv.features, job.features))

    return router
