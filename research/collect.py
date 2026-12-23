"""Build a public metadata snapshot without storing abstract text."""
import csv
import hashlib
import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import URLError

BASE = Path(__file__).parent / "snapshot"
TERM = "DHIS2[tiab] AND 2015:2024[dp]"
PATTERNS = {
    "completeness": r"\b(?:in)?completeness\b",
    "timeliness": r"\btimeliness\b",
    "feedback": r"\bfeedback\b",
    "mentorship": r"\bmentor(?:ship|ing|s)?\b",
}


def request(endpoint, **params):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/" + endpoint + ".fcgi?" + urlencode(params)
    for attempt in range(4):
        time.sleep(0.45 * 2**attempt)
        try:
            with urlopen(url, timeout=45) as response:
                return response.read()
        except (URLError, TimeoutError):
            if attempt == 3:
                raise


def clean(element):
    return " ".join("".join(element.itertext()).split()) if element is not None else ""


def parse(xml):
    for paper in ET.fromstring(xml).findall("PubmedArticle/MedlineCitation"):
        title = clean(paper.find("Article/ArticleTitle"))
        abstract = " ".join(map(clean, paper.findall("Article/Abstract/AbstractText"))).strip()
        date = paper.find("Article/Journal/JournalIssue/PubDate")
        year = (date.findtext("Year") or date.findtext("MedlineDate", ""))[:4]
        text = title + " " + abstract
        yield dict(pmid=paper.findtext("PMID"), year=int(year),
                   journal=clean(paper.find("Article/Journal/ISOAbbreviation")),
                   abstract_present=int(bool(abstract)),
                   **{key: int(bool(re.search(pattern, text, re.I)))
                      for key, pattern in PATTERNS.items()})


def collect():
    search = json.loads(request("esearch", db="pubmed", term=TERM, retmode="json",
                                retmax=9999))["esearchresult"]
    ids = search["idlist"]
    if not ids or len(set(ids)) != len(ids) or len(ids) != int(search["count"]):
        raise ValueError("Incomplete or duplicate search results")
    rows, hashes = [], []
    for offset in range(0, len(ids), 40):
        batch = ids[offset:offset+40]
        xml = request("efetch", db="pubmed", id=",".join(batch), retmode="xml")
        records = list(parse(xml))
        if sorted(r["pmid"] for r in records) != sorted(batch):
            raise ValueError("Missing or unexpected EFetch records")
        hashes.append(hashlib.sha256(xml).hexdigest())
        rows.extend(records)
        print(len(rows), "of", len(ids), flush=True)
    path = BASE / "papers.csv"
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: r["pmid"]))
    manifest = dict(query=TERM, translation=search["querytranslation"], count=len(ids),
                    retrieved=datetime.now(timezone.utc).isoformat(), ids=ids,
                    patterns=PATTERNS, batch_size=40, xml_sha256=hashes,
                    csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")


if __name__ == "__main__":
    collect()
