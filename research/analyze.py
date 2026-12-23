"""Validate the two snapshots and reproduce every research table offline."""
import hashlib
import json
from pathlib import Path

import pandas as pd

from research.collect import BASE, PATTERNS, TERM
from research.kenya import PROGRAMS

OUT = Path(__file__).parent / "results"
METRICS = ["completeness", "timeliness"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def load(name, metadata):
    path = BASE / name
    meta = json.loads((BASE / metadata).read_text())
    require(hashlib.sha256(path.read_bytes()).hexdigest() == meta["csv_sha256"],
            f"Snapshot changed: {name}")
    return pd.read_csv(path), meta


def summarize(data):
    keys = ["program", "year"]
    require(not data.isna().any().any(), "Missing cell")
    expected = {(p, y, c) for p in PROGRAMS for y in range(
        2012 if p in ("BS", "VMMC") else 2011, 2019)
        for c in ["Best", "Average", "Poor", "Outlier"]}
    require(len(data) == len(expected) and
            set(zip(data.program, data.year, data.cluster)) == expected, "Invalid cluster keys")
    require(data.n.ge(0).all() and data.n.mod(1).eq(0).all(), "Invalid count")
    require(((data.timeliness >= 0) & (data.timeliness <= data.completeness)
             & (data.completeness <= 100)).all(), "Invalid percentages")
    counts = data.groupby(keys).n.sum()
    require(counts.gt(0).all(), "Empty programme-year")
    weighted = data.copy()
    weighted[METRICS] = data[METRICS].mul(data.n, axis=0)
    rates = weighted.groupby(keys)[METRICS].sum().div(counts, axis=0)
    rates["facilities"] = counts
    rates["gap_pp"] = rates.completeness - rates.timeliness
    rates["missing_pct"] = 100 - rates.completeness
    return rates.reset_index()


def literature(papers, meta):
    require(meta["patterns"] == PATTERNS and meta["query"] == TERM, "Stale search definition")
    require(papers.pmid.is_unique and len(papers) == meta["count"]
            and sorted(papers.pmid.astype(str)) == sorted(meta["ids"]), "PMID mismatch")
    require(papers[[*PATTERNS, "abstract_present"]].isin([0, 1]).all().all(), "Invalid indicator")
    tables = []
    for group, frame in [("All hits", papers),
                         ("Issue year 2015–2024", papers[papers.year.between(2015, 2024)]),
                         ("With abstract", papers[papers.abstract_present == 1])]:
        for term in PATTERNS:
            tables.append(dict(sample=group, term=term, mentions=int(frame[term].sum()),
                               records=len(frame), percent=100*frame[term].mean()))
    return pd.DataFrame(tables)


def build():
    clusters, _ = load("clusters.csv", "kenya.json")
    papers, meta = load("papers.csv", "manifest.json")
    rates = summarize(clusters)
    terms = literature(papers, meta)
    start = rates[rates.year == 2016].set_index("program")
    end = rates[rates.year == 2018].set_index("program")
    changes = (end[METRICS+["gap_pp"]] - start[METRICS+["gap_pp"]]).add_suffix("_change_pp")
    changes.columns = ["completeness_change_pp", "timeliness_change_pp", "gap_change_pp"]
    changes["min_facilities"] = rates[rates.year >= 2016].groupby("program").facilities.min()
    changes = changes.reset_index()
    audit = dict(papers=len(papers), without_abstract=int((papers.abstract_present == 0).sum()),
                 outside_issue_window=int((~papers.year.between(2015, 2024)).sum()),
                 cluster_rows=len(clusters), zero_weight=int(clusters.n.eq(0).sum()),
                 program_years=len(rates))
    return {"annual": rates, "changes": changes, "mentions": terms}, audit


if __name__ == "__main__":
    tables, audit = build()
    OUT.mkdir(exist_ok=True)
    for name, data in tables.items():
        data.to_csv(OUT / f"{name}.csv", index=False, float_format="%.4f")
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2)+"\n")
    print(audit)
