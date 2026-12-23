"""Extract only aggregate published cells from Gesicho et al., Tables 3–8."""
import csv
import re
import hashlib
import json
from urllib.request import urlopen
from datetime import datetime, timezone
from xml.etree import ElementTree
from research.collect import BASE, clean

URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7789797/fullTextXML"
PROGRAMS = ["HTC", "PMTCT", "CRT", "VMMC", "PEP", "BS"]


def extract(xml):
    doc = ElementTree.fromstring(xml)
    for table, program in enumerate(PROGRAMS, 3):
        rows = [[clean(cell) for cell in tr] for tr in
                doc.find(f".//table-wrap[@id='Tab{table}']").findall(".//tr")]
        for offset in range(0, len(rows), 4):
            years, groups, complete, timely = rows[offset:offset+4]
            if "completeness" not in complete[0] or "timeliness" not in timely[0]:
                raise ValueError("Unexpected source layout")
            for i, label in enumerate(groups[1:]):
                if not label:
                    continue
                match = re.fullmatch(r"(Best|Average|Poor|Outlier)\s*n\s*=\s*(\d+)", label)
                if not match:
                    raise ValueError(label)
                yield dict(table=table, program=program, year=int(years[1+i//4]),
                           cluster=match[1], n=int(match[2]),
                           completeness=float(complete[i+1]), timeliness=float(timely[i+1]))


def save(xml):
    rows = list(extract(xml))
    if len(rows) != 184:
        raise ValueError("Expected 46 programme-years with four groups each")
    path = BASE / "clusters.csv"
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    info = dict(source=URL, retrieved=datetime.now(timezone.utc).isoformat(),
                xml_sha256=hashlib.sha256(xml).hexdigest(),
                csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (BASE / "kenya.json").write_text(json.dumps(info, indent=2)+"\n")


if __name__ == "__main__":
    with urlopen(URL, timeout=90) as response:
        save(response.read())
