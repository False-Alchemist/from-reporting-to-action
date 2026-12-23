import csv
from datetime import date
from pathlib import Path

import streamlit as st

from research.dashboard import display
from reporting import classify, metrics

DATA = Path(__file__).parent / "data"
AS_OF = date(2025, 4, 12)
st.set_page_config(page_title="From Reporting to Action", layout="wide")


def read(name):
    with (DATA / name).open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


st.html("""
<style>
.stMainBlockContainer{max-width:1150px;padding:3.6rem 2rem}
[data-testid="stHeader"]{background:transparent;height:2.8rem}
.kicker{letter-spacing:2px;font:bold 12px sans-serif;color:#086b64}
.hero{font:bold clamp(30px,4vw,46px)/1.25 sans-serif;letter-spacing:-1.6px;margin:8px 0}
.note,.sub{color:#516676;font-size:15px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:4px 0 10px}
.stat{border-radius:12px;padding:16px 20px;background:#eff6f5}
.stat b{display:block;font:bold 32px sans-serif;margin:6px 0}
.stat span,.unit{font-weight:600}
.stat small{color:#516676}
.flag{display:grid;grid-template-columns:19% 46% 35%;border-top:1px solid #dbe3e6;
padding:18px 0;line-height:1.45;font-size:15px}
.flag>div{padding-right:18px}
.badge{display:inline-block;font:bold 12px sans-serif;border-radius:6px;padding:4px 9px;margin:5px 0}
.ref{display:block;text-decoration:none!important;font-size:14px;margin-bottom:4px}
.ref:hover{text-decoration:underline!important}
@media(max-width:680px){.stats{grid-template-columns:1fr 1fr}.flag{display:block}.flag>div{margin-bottom:10px}.stMainBlockContainer{padding:3rem 1rem}}
</style>""")
view = st.radio("Workspace", ["Research findings", "Synthetic reporting demo"], horizontal=True, label_visibility="collapsed")
if view == "Research findings":
    display()
    st.stop()
st.html("""<div class="kicker">DHIS2-STYLE REPORTING &nbsp; / &nbsp; SYNTHETIC DEMO</div>
<div class="hero">From Reporting to Action</div>
<div class="note">Fictional monthly reports as of 12 April 2025. This demo tracks submissions only and cannot measure intervention effects.</div>
""")
papers = {p["pmid"]: p for p in read("evidence.csv")}
reports = classify(read("synthetic_reports.csv"), AS_OF)
queue, library = st.tabs(["Reporting overview", "Published evidence"])
with queue:
    left, right = st.columns([2, 1], vertical_alignment="bottom")
    months = sorted({r["period"] for r in reports}, reverse=True)
    period = left.radio("Reporting period", months, horizontal=True,
                                    format_func=lambda m: date.fromisoformat(m+"-01").strftime("%B %Y"),
                                    )
    selected = right.selectbox("Show in follow-up list", ["All flags", "Missing", "Late"])
    month = [r for r in reports if r["period"] == period]
    m = metrics(month)
    n, received = m["expected"], m["received"]
    cards = [
        ("Completeness", f'{m["completeness"]:.0%}', f"{received} of {n} received", "#eff6f5"),
        ("Timeliness", f'{m["timeliness"]:.0%}', f'{received-m["late"]} of {n} on time', "#eff6f5"),
        ("Missing", m["missing"], "Still outstanding", "#fff0ed"),
        ("Late", m["late"], "Received after deadline", "#fff5df"),
    ]
    st.html('<div class="stats">' + "".join(
        f'<div class="stat" style="background:{color}"><span>{label}</span><b>{value}</b><small>{detail}</small></div>'
        for label, value, detail, color in cards) + "</div>")
    flags = [r for r in month if r["status"] != "On time" and selected in ("All flags", r["status"])]
    st.subheader(f"Suggested follow-ups ({len(flags)})")
    st.caption("Papers provide context for the suggestions. No paper tested these rules.")
    for r in sorted(flags, key=lambda x: (x["status"] == "Late", -x["days"])):
        missing = r["status"] == "Missing"
        repeat = any(p["unit"] == r["unit"] and p["period"] < period
                     and p["status"] != "On time" for p in reports)
        if missing:
            action = "Check the submission log for a sync issue. If the report is absent, agree on a submission date with the reporting lead."
            ids = ["35773852", "40130784"]
            color = "#942f28;background:#ffebe7"
            timing = f'{r["days"]} days overdue'
        else:
            action = "Share the receipt date with the team. Identify the delayed step and agree on a target date for the next cycle."
            ids = ["33407380", "31014352"]
            color = "#815000;background:#fff1ce"
            timing = f'Received {r["received"]:%d %b} · {r["days"]}d late'
        if repeat:
            action += " A prior flag exists. Offer a mentor-led walkthrough if useful."
            ids.append("24950878" if missing else "33741662")
        links = "".join(f'<a class="ref" target="_blank" rel="noopener" href="{p["url"]}" title="{p["title"]}">'
                        f'{p["topic"]} · PMID {pid} ↗</a>' for pid in ids for p in [papers[pid]])
        due = date.fromisoformat(r["due"])
        st.html(f"""<div class="flag"><div><div class="unit">{r["unit"]}</div>
        <span class="badge" style="color:{color}">{r["status"]}</span>
        <div class="sub">Due {due:%d %b}</div></div>
        <div><b>{timing}</b><br>{action}</div><div>{links}</div></div>""")
    with st.expander("All expected reports for this period"):
        st.dataframe(month, hide_index=True, width="stretch")
    st.download_button("Download synthetic reports", (DATA/"synthetic_reports.csv").read_bytes(),
                       "synthetic_reports.csv", "text/csv")

with library:
    st.subheader("Published evidence")
    st.write("Six selected PubMed records. Notes explain relevance to the demo. Clinical mentorship studies concern care delivery and provide indirect context only.")
    for pid, paper in papers.items():
        st.markdown(f'**{paper["topic"]}** · {paper["author"]} et al. ({paper["year"]}) · {paper["journal"]}')
        st.markdown(f'[{paper["title"]} PMID {pid} ↗]({paper["url"]})')
        st.caption(paper["relevance"])
        st.divider()
    st.download_button("Download evidence table", (DATA/"evidence.csv").read_bytes(),
                       "evidence.csv", "text/csv")
