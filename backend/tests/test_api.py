import pytest
from fastapi.testclient import TestClient
from app.main import app

account = dict(email="dev@example.com", password="test-password")
base = "/api/v1"


@pytest.fixture
def client(schema):
    with TestClient(app, base_url="http://testserver/api/v1/") as c:
        yield c


def test_auth(client):
    assert client.get("health").json()["status"] == "ok"
    assert client.post("register", json=account).status_code == 201
    assert client.post("register", json=account).status_code == 409
    assert (
        client.post("login", json=dict(account, password="wrong-password")).status_code
        == 401
    )
    token = client.post("login", json=account).json()["access_token"]
    assert (
        client.get("me", headers={"Authorization": "Bearer " + token}).json()["id"] == 1
    )
    assert client.get("me", headers={"Authorization": "Bearer bad"}).status_code == 401


def test_workspace(client):
    from io import BytesIO
    from docx import Document

    def signup(email):
        token = client.post("register", json=dict(account, email=email)).json()[
            "access_token"
        ]
        client.headers.update({"Authorization": "Bearer " + token})

    signup("one@example.org")
    doc = Document()
    doc.add_paragraph("Python SQL 3 years")
    buf = BytesIO()
    doc.save(buf)
    assert (
        client.post("resumes", files={"file": ("cv.docx", buf.getvalue())}).status_code
        == 201
    )
    assert (
        client.post("resumes", files={"file": ("bad.pdf", b"bad")}).status_code == 422
    )
    for name, body in [("Frontend", "React and CSS"), ("Data", "Python SQL")]:
        assert (
            client.post("jobs", json=dict(title=name, description=body)).status_code
            == 201
        )
    assert client.get("resumes/1/recommendations").json()[0]["title"] == "Data"
    assert client.get("resumes/1/match/2").json()["score"] == 100
    assert client.get("resumes/1/interview/2").json()["questions"]
    assert client.delete("documents/jobs/1").status_code == 200
    signup("two@example.org")
    assert client.get("workspace").json() == {"resumes": [], "jobs": []}
    assert client.get("resumes/1/match/2").status_code == 404
    assert client.delete("documents/resumes/1").status_code == 404


def test_expired(client):
    import jwt
    from app.main import secret

    client.post("register", json=account)
    expired = jwt.encode(
        {"iat": 1000, "exp": 1001, "sub": "1"}, secret, algorithm="HS256"
    )
    assert (
        client.get(
            "workspace", headers={"Authorization": "Bearer " + expired}
        ).status_code
        == 401
    )
