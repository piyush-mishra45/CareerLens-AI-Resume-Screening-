from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import re
from .lightweight import make_lookup
from docx import Document
from pypdf import PdfReader


def extract(filename, raw):
    if len(raw) > 5 * 1024**2:
        raise ValueError("Maximum upload is 5 MB")
    ext = Path(filename).suffix.lower()
    try:
        if ext == ".pdf" and raw.startswith(b"%PDF"):
            reader = PdfReader(BytesIO(raw))
            if reader.is_encrypted or len(reader.pages) > 25:
                raise ValueError
            lines = [page.extract_text() for page in reader.pages]
        elif ext == ".docx":
            with ZipFile(BytesIO(raw)) as bundle:
                if sum(f.file_size for f in bundle.infolist()) > 25 * 1024**2:
                    raise ValueError
            doc = Document(BytesIO(raw))
            lines = [p.text for p in doc.paragraphs]
            lines.extend(
                cell.text
                for table in doc.tables
                for row in table.rows
                for cell in row.cells
            )
        else:
            raise ValueError
        text = "\n".join(lines).replace("\x00", "").strip()
    except Exception as exc:
        raise ValueError(
            "Use an unlocked PDF (up to 25 pages) or a valid DOCX"
        ) from exc
    if not text or len(text) > 80000:
        raise ValueError(
            "Use a text-based resume with 1–80,000 characters. Scans need OCR."
        )
    return text


terms = """Python|Java|JavaScript,JS|TypeScript,TS|React,React.js,ReactJS|Node.js,NodeJS|Angular|Vue|HTML|CSS|Tailwind CSS,Tailwind|C++|C#|Go,Golang|Rust|PHP|Swift|Kotlin|Spring Boot|Django|Flask|FastAPI|SQL|MySQL|PostgreSQL,Postgres|MongoDB|Redis|SQLite|SQLAlchemy|Docker|Kubernetes,K8s|Linux|Git|GitHub Actions|CI/CD|AWS,Amazon Web Services|Azure|GCP,Google Cloud|REST API,REST APIs,RESTful APIs|GraphQL|Microservices|Pytest|Selenium|Excel,Microsoft Excel|Power BI,PowerBI|Tableau|Pandas|NumPy|Matplotlib|Seaborn|Statistics|Machine Learning,ML|Deep Learning|NLP,Natural Language Processing|spaCy|PyTorch|TensorFlow|Scikit-learn,sklearn|Spark,PySpark|Kafka|Airflow|ETL|Snowflake|Data Analysis|Data Visualization|LLM,LLMs|RAG|Communication|Leadership|Agile|Scrum|Figma|Terraform|Jenkins|PowerShell|Bash|Cybersecurity"""
try:
    import spacy
except ModuleNotFoundError as exc:
    if exc.name != "spacy":
        raise
    find_skills = make_lookup(terms)
else:
    from spacy.matcher import PhraseMatcher
    nlp = spacy.blank("en")
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    for group in terms.split("|"):
        aliases = group.split(",")
        matcher.add(aliases[0], [nlp.make_doc(a) for a in aliases])

    def find_skills(line):
        for key, _, _ in matcher(nlp.make_doc(line)):
            yield nlp.vocab.strings[key]


degrees = [
    r"\b(?:bachelor\w*|b\.?tech|bsc|bca|b\.?e)\b",
    r"\b(?:master\w*|m\.?tech|msc|mca|mba)\b",
    r"\b(?:phd|doctorate)\b",
]
certs = [
    "AWS Certified Solutions Architect",
    "PMP",
    "CCNA",
    "CISSP",
    "Azure Fundamentals",
]


def parse(text, job=False):
    evidence, required, preferred = {}, set(), set()
    optional = False
    for line in re.split(r"[\n;]|(?<=\.)\s+", text):
        if re.search(r"\b(required|mandatory|must|essential|minimum)\b", line, re.I):
            optional = False
        elif re.search(
            r"\b(preferred|optional|bonus|nice.to.have|a plus)\b", line, re.I
        ):
            optional = True
        for skill in find_skills(line):
            evidence.setdefault(skill, line.strip()[:350])
            (preferred if optional else required).add(skill)
    if job:
        text = re.sub(
            r"(\d+)\s*[-–]\s*\d+(?=\s*(?:years?|yrs?))", r"\1", text, flags=re.I
        )
    years = re.findall(r"\b(\d{1,2}(?:\.\d+)?)\+?\s*(?:years?|yrs?)\b", text, re.I)
    levels = [
        i for i, pattern in enumerate(degrees, 1) if re.search(pattern, text, re.I)
    ]
    result = dict(
        skills=sorted(evidence),
        evidence=evidence,
        years=max(map(float, years), default=None),
        education=(min if job else max)(levels, default=None),
        certifications=[c for c in certs if re.search(r"\b" + c + r"\b", text, re.I)],
    )
    if job:
        result.update(required=sorted(required), preferred=sorted(preferred - required))
    return result
