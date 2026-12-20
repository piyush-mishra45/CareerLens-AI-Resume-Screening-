import pytest
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.db import User, engine


def test_unique(schema):
    with Session(engine) as db:
        db.add_all([User(email="test", password_hash="x") for _ in range(2)])
        with pytest.raises(IntegrityError):
            db.commit()
