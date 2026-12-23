"""End-of-day reporting metrics for one expected return per unit and period."""
from datetime import date


def classify(rows, as_of):
    seen = set()
    results = []
    for row in rows:
        key = row["unit"], row["period"]
        if key in seen:
            raise ValueError(f"Duplicate expectation {key}")
        seen.add(key)
        due = date.fromisoformat(row["due"])
        if due > as_of:
            continue
        received = date.fromisoformat(row["received"]) if row["received"] else None
        if received and received > as_of:
            received = None
        days = max(0, ((received or as_of) - due).days)
        status = "Missing" if not received else "Late" if days else "On time"
        results.append(dict(row, received=received, days=days, status=status))
    return results


def metrics(reports):
    expected = len(reports)
    missing = sum(r["status"] == "Missing" for r in reports)
    late = sum(r["status"] == "Late" for r in reports)
    received = expected - missing
    return dict(expected=expected, missing=missing, late=late, received=received,
                completeness=received / expected if expected else None,
                timeliness=(received - late) / expected if expected else None)
