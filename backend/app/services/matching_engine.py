from functools import lru_cache
import os
from .lightweight import tfidf

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
except ModuleNotFoundError as exc:
    if exc.name != "sklearn":
        raise
    TfidfVectorizer = None

WEIGHTS = dict(skills=40, similarity=25, experience=20, education=10, certifications=5)


@lru_cache(maxsize=1)
def encoder(name):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(name, trust_remote_code=False)


def similarities(query, choices):
    name = os.getenv("EMBEDDING_MODEL", "").strip()
    if name:
        matrix = encoder(name).encode([query, *choices], normalize_embeddings=True)
        return (matrix[1:] @ matrix[0]).clip(0, 1).tolist(), name
    if TfidfVectorizer is None:
        return tfidf(query, choices), "TF-IDF"
    matrix = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)).fit_transform(
        [query, *choices]
    )
    return (matrix[1:] @ matrix[0].T).toarray().ravel().clip(0, 1).tolist(), "TF-IDF"


def match(candidate, job):
    have = set(candidate["skills"])
    req, pref = set(job["required"]), set(job["preferred"])
    target = req | pref
    scores, unknown = {}, []
    method = None
    if target:
        groups = [
            (group, weight) for group, weight in [(req, 0.8), (pref, 0.2)] if group
        ]
        scores["skills"] = sum(
            w * len(group & have) / len(group) for group, w in groups
        ) / sum(w for _, w in groups)
        if have:
            values, method = similarities(
                ", ".join(sorted(target)), [", ".join(sorted(have))]
            )
            scores["similarity"] = values[0]
        else:
            unknown.append("similarity")
    for field, key in [("years", "experience"), ("education", "education")]:
        if job[field]:
            if candidate[field] is None:
                unknown.append(key)
            elif field == "years":
                scores[key] = min(1, candidate[field] / job[field])
            else:
                scores[key] = float(candidate[field] >= job[field])
    certs = set(job["certifications"])
    if certs:
        scores["certifications"] = len(
            certs.intersection(candidate["certifications"])
        ) / len(certs)
    total = sum(WEIGHTS[k] for k in scores)
    weights = {k: WEIGHTS[k] / total for k in scores}
    return dict(
        score=round(100 * sum(weights[k] * v for k, v in scores.items()), 1)
        if total
        else None,
        weight_coverage=total,
        effective_weights=weights,
        components=scores,
        uncertain=unknown,
        matched=sorted(target & have),
        missing=sorted(req - have),
        missing_preferred=sorted(pref - have),
        evidence={k: candidate["evidence"][k] for k in sorted(target & have)},
        method=method,
    )
