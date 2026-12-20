from io import BytesIO
import pytest
from docx import Document
from reportlab.pdfgen.canvas import Canvas
from app.services.parsing import extract, parse


def test_docx():
    doc = Document()
    doc.add_table(rows=1, cols=1).cell(0, 0).text = "Python and Postgres"
    stream = BytesIO()
    doc.save(stream)
    assert parse(extract("cv.docx", stream.getvalue()))["skills"] == [
        "PostgreSQL",
        "Python",
    ]


def test_pdf():
    stream = BytesIO()
    pdf = Canvas(stream)
    pdf.drawString(30, 700, "2 years of SQL")
    pdf.save()
    assert parse(extract("cv.pdf", stream.getvalue()))["years"] == 2


def test_invalid():
    with pytest.raises(ValueError):
        extract("bad.docx", b"invalid")


def test_job():
    job = parse("Required: Python, JS, SQL. Preferred: Docker and Power BI", True)
    assert job["required"] == ["JavaScript", "Python", "SQL"]
    assert job["preferred"] == ["Docker", "Power BI"]


def test_range():
    assert parse("3-5 years Python", True)["years"] == 3
