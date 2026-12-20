import os
import tempfile
from pathlib import Path
from secrets import token_hex
import pytest

tmp = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(tmp.name) / "test.db").as_posix()
os.environ["JWT_SECRET"] = token_hex(32)
from app.db import Base, engine


@pytest.fixture
def schema():
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)
    engine.dispose()


os.environ["EMBEDDING_MODEL"] = ""
