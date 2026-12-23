"""Refresh the curated bibliography with one NCBI EFetch call."""
import csv
import io
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

DATA = Path(__file__).parent / "data"
# Topic, discovery query, and editorial relevance note, keyed by frozen PMID.
REPORT = "DHIS2", "DHIS2 AND timeliness AND Kenya"
AUDIT = "Audit and feedback", "audit feedback AND actionable AND Ivers"
MENTOR = "Clinical mentorship", '"clinical mentorship" AND Rwanda'
SELECTION = {
    "35773852": (*REPORT, "A Kenyan dashboard used separate DHIS2 completeness and timeliness indicators."),
    "33407380": (*REPORT, "Reporting patterns varied across groups and over time. Check prior periods before following up."),
    "40130784": (*AUDIT, "This review discusses specific action plans as a possible feature of useful feedback."),
    "31014352": (*AUDIT, "A review of comparators discusses explicit targets and the limits of trends alone."),
    "33741662": (*MENTOR, "Mentors describe programme constraints in Rwanda. Ask what support is feasible."),
    "24950878": (*MENTOR, "Interviews explore how workers perceived clinical mentorship. Ask whether coaching would be welcome."),
}
URL = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id="
       + ",".join(SELECTION) + "&retmode=xml")


def extract(xml, retrieved):
    records = {a.findtext("PMID"): a for a in ElementTree.fromstring(xml).findall(
        "PubmedArticle/MedlineCitation")}
    if records.keys() != SELECTION.keys():
        raise ValueError("PubMed returned an unexpected set of PMIDs")
    for pmid, (topic, query, note) in SELECTION.items():
        article = records[pmid].find("Article")
        title = "".join(article.find("ArticleTitle").itertext())
        yield dict(topic=topic, pmid=pmid, title=title,
                   author=article.findtext("AuthorList/Author/LastName"),
                   year=article.findtext("Journal/JournalIssue/PubDate/Year"),
                   journal=article.findtext("Journal/ISOAbbreviation"),
                   url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                   relevance=note, query=query, retrieved_utc=retrieved)


if __name__ == "__main__":
    with urlopen(URL, timeout=30) as response:
        rows = list(extract(response.read(), datetime.now(timezone.utc).date().isoformat()))
    if not all(all(row.values()) for row in rows):
        raise ValueError("Incomplete citation")
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (DATA / "evidence.csv").write_text(buffer.getvalue(), encoding="utf-8")
