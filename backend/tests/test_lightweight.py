import pytest
from app.services.parsing import terms
from app.services.lightweight import make_lookup, tfidf
from app.services.matching_engine import similarities


def test_lookup_boundaries():
    lookup = make_lookup(terms)
    assert list(lookup("C++ C# Power  BI Node.js REST APIs JS Postgres")) == [
        "C++", "C#", "Power BI", "Node.js", "REST API", "JavaScript", "PostgreSQL"]
    assert not list(lookup("SQLAlchemyXYZ myPythonized"))


@pytest.mark.parametrize("query", ["Python, SQL", "C# + R", "Data engineer", "Vue", "React JS"])
def test_against_sklearn(query):
    pytest.importorskip("sklearn")
    choices = ["SQL, Python", "ETL with SQL", "React C# R", "Machine Learning", query]
    values, _ = similarities(query, choices)
    assert tfidf(query, choices) == pytest.approx(values, abs=1e-12)
