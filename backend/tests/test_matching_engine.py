import numpy as np
import pytest
from app.services import matching_engine as engine
from app.services.parsing import parse


def score(cv, jd):
    return engine.match(parse(cv), parse(jd, True))


def test_full():
    text = "Python SQL 3 years Bachelor PMP"
    result = score(text, text)
    assert result["score"] == 100 and result["weight_coverage"] == 100


def test_redistribution():
    result = score("3 years", "6 years")
    assert result["effective_weights"] == {"experience": 1}
    assert result["score"] == 50


def test_unknown():
    result = score("SQL", "SQL 3 years")
    assert result["uncertain"] == ["experience"] and result["score"] == 100


def test_evidence():
    result = score("Used SQL", "SQL Python; preferred: Docker")
    assert result["missing"] == ["Python"]
    assert result["evidence"] == {"SQL": "Used SQL"}
    assert result["missing_preferred"] == ["Docker"]


def test_repeatable():
    assert score("SQL", "SQL Python") == score("SQL", "SQL Python")


def test_identity():
    assert score("Alice\nPython", "Python") == score("Bob\nPython", "Python")


def test_empty():
    assert score("Python", "Seeking engineer")["score"] is None


def test_transformer_adapter(monkeypatch):
    class Model:
        def encode(self, items, normalize_embeddings):
            assert normalize_embeddings and len(items) == 2
            return np.eye(2)

    monkeypatch.setenv("EMBEDDING_MODEL", "stub")
    monkeypatch.setattr(engine, "encoder", lambda name: Model())
    assert score("Python", "SQL")["components"]["similarity"] == 0
