"""Standard-library skill lookup and TF-IDF for small serverless deployments."""
from collections import Counter
from math import log, sqrt
import re


def make_lookup(terms):
    names = {}
    for group in terms.split("|"):
        canonical, *aliases = group.split(",")
        for name in [canonical, *aliases]:
            names[name.lower()] = canonical
    alternatives = "|".join(re.escape(a) for a in sorted(names, key=len, reverse=True))
    pattern = re.compile(r"(?<!\w)(?:" + alternatives + r")(?!\w)")

    def find_skills(line):
        for result in pattern.finditer(" ".join(line.lower().split())):
            yield names[result.group()]

    return find_skills


def grams(text):
    # Match char_wb(2,4), including its single token for a short padded word.
    for word in text.lower().split():
        padded = " " + word + " "
        for n in range(2, 5):
            for start in range(max(1, len(padded) - n + 1)):
                yield padded[start:start+n]
            if len(padded) <= n:
                break


def tfidf(query, choices):
    counts = [Counter(grams(s)) for s in [query, *choices]]
    df = Counter(key for doc in counts for key in doc)
    idf = {k: 1 + log((1 + len(counts)) / (1 + freq)) for k, freq in df.items()}

    def normalize(doc):
        vec = {k: count * idf[k] for k, count in doc.items()}
        scale = sqrt(sum(v*v for v in vec.values())) or 1
        return {k: v/scale for k, v in vec.items()}

    first, *others = map(normalize, counts)
    return [min(1.0, sum(v * first.get(k, 0) for k, v in row.items())) for row in others]
