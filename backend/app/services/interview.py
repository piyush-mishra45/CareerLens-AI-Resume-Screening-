from app.services.matching_engine import similarities

BANK = [
    (
        "SQL PostgreSQL MySQL",
        "A join doubled your sales totals. How would you find and correct the cause?",
        "Check key uniqueness, compare row counts and aggregate at the right grain.",
    ),
    (
        "Python Pandas NumPy ETL",
        "How would you process a CSV larger than available memory?",
        "Explain chunking, data types, aggregation and validation.",
    ),
    (
        "FastAPI Django Flask REST API",
        "How would you prevent duplicate writes when a client retries a POST?",
        "Discuss idempotency keys, transactions and concurrent requests.",
    ),
    (
        "Machine Learning NLP Scikit-learn PyTorch",
        "Your model performs well offline but poorly after launch. What would you inspect?",
        "Discuss leakage, drift, evaluation splits and monitoring.",
    ),
    (
        "React JavaScript TypeScript",
        "How would you stop a stale search response from replacing newer results?",
        "Explain cancellation, request IDs, loading states and tests.",
    ),
    (
        "Docker Kubernetes AWS Azure",
        "How would you release a service without dropping requests?",
        "Cover readiness, gradual rollout, metrics and rollback.",
    ),
    (
        "Power BI Excel Tableau Data Analysis",
        "Two dashboards disagree on revenue. How would you reconcile them?",
        "Compare definitions, date filters, joins and refresh times.",
    ),
    (
        "Git Agile Leadership Communication",
        "How did you resolve a disagreement during delivery?",
        "Give the situation, your decision, the trade-off and a measurable result.",
    ),
]


def questions(job, result):
    focus = result["missing"] + result["matched"] + result["missing_preferred"]
    values, method = similarities(
        job.title + " " + " ".join(focus), [row[0] for row in BANK]
    )
    ranked = sorted(range(len(BANK)), key=lambda i: -values[i])
    items = [
        {"question": BANK[i][1], "hint": BANK[i][2]}
        for i in ranked[:2]
        if values[i] > 0.04
    ]
    if result["missing"]:
        items.append(
            {
                "question": f"How would you demonstrate {result['missing'][0]} in a small project?",
                "hint": "Be clear about what you have tried and how you would test it.",
            }
        )
    if result["matched"]:
        items.append(
            {
                "question": f"Describe a decision you made while using {result['matched'][0]}.",
                "hint": "Use a real example, compare alternatives and quantify the outcome.",
            }
        )
    items.append(
        {
            "question": f"What would you prioritize in your first month as {job.title}?",
            "hint": "Connect one requirement to a deliverable and define success.",
        }
    )
    return {"method": method, "questions": items}
