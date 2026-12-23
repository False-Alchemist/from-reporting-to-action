"""Streamlit views backed only by the checked research inputs."""
import altair as alt
import pandas as pd
import streamlit as st

from research.analyze import BASE, build
from research.collect import PATTERNS

LABELS = {"HTC": "HIV testing and counselling", "CRT": "Care and treatment",
          "PMTCT": "Prevention of mother-to-child transmission",
          "PEP": "Post-exposure prophylaxis", "VMMC": "Voluntary medical male circumcision",
          "BS": "Blood safety"}
ARTICLE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7789797/"


def display():
    tables, audit = build()
    annual = tables["annual"]
    changes = tables["changes"]
    falling = changes.timeliness_change_pp.lt(0).sum()
    narrower = changes.gap_change_pp.lt(0).sum()
    st.html("""<div class="kicker">KENYA &nbsp; / &nbsp; SECONDARY RESEARCH &nbsp; / &nbsp; 2011–2018</div>
    <div class="hero">From Reporting to Action</div>""")
    st.write(f"**On-time reporting fell in {falling} of 6 HIV programs from 2016 to 2018.** "
             f"In {narrower}, the gap between received and on-time reports shrank because "
             "completeness fell even faster. Looking at delays alone would miss that decline.")
    st.caption(f"Reanalysis of published group averages from [Gesicho et al., Tables 3–8]({ARTICLE}#Tab3). "
               "The groups change over time. These figures cannot tell us what caused the changes.")
    trends, compare, literature, methods = st.tabs(
        ["Reporting trends", "Compare programs", "PubMed research", "Methods & data"])
    with trends:
        left, right = st.columns([2, 1])
        code = left.selectbox("Program", list(LABELS), format_func=LABELS.get)
        series = annual[annual.program == code].copy()
        year = right.selectbox("Inspect a year", series.year.tolist()[::-1])
        row = series[series.year == year].iloc[0]
        cards = [("Received", row.completeness, "#eff6f5"), ("On time", row.timeliness, "#edf3ff"),
                 ("Late", row.gap_pp, "#fff5df"), ("Missing", row.missing_pct, "#fff0ed")]
        st.html('<div class="stats">' + "".join(
            f'<div class="stat" style="background:{bg}"><span>{label}</span><b>{value:.1f}%</b></div>'
            for label, value, bg in cards) + "</div>")
        st.caption(f"{year}  ·  {row.facilities:,} facilities  ·  Average percentages of expected reports. "
                   "Received includes both on-time and late reports. Values are rounded.")
        series = series.rename(columns={"completeness": "Received", "timeliness": "On time"})
        plot = series.melt(id_vars=["year", "facilities"], value_vars=["Received", "On time"],
                           var_name="Measure", value_name="Percent")
        chart = alt.Chart(plot).mark_line(point=True, strokeWidth=3).encode(
            x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Percent:Q", title="Average of facility rates (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color("Measure:N", scale=alt.Scale(domain=["Received", "On time"],
                            range=["#08776d", "#365dc4"]), legend=alt.Legend(orient="top", title=None)),
            tooltip=["year:O", "Measure:N", alt.Tooltip("Percent:Q", format=".2f"), "facilities:Q"]
        ).properties(height=265)
        st.altair_chart(chart, use_container_width=True)
        st.write(f"In {year}, the average facility had **{row.missing_pct:.1f}% missing** and "
                 f"**{row.gap_pp:.1f}% late**. Check whether reports arrived before investigating delays.")
        with st.expander("See the four source groups behind this estimate"):
            data = pd.read_csv(BASE / "clusters.csv")
            selected = data[(data.program == code) & (data.year == year)]
            st.dataframe(selected, hide_index=True, width="stretch")
            st.markdown(f"[Open the published table]({ARTICLE}#Tab{selected.table.iloc[0]})")
    with compare:
        st.subheader("How did reporting change from 2016 to 2018?")
        st.write("Each number is the 2018 rate minus the 2016 rate in percentage points. "
                 "A negative value means the rate fell.")
        large = st.checkbox("Only programs with at least 100 facilities every year from 2016 to 2018")
        df = changes[changes.min_facilities >= 100].copy() if large else changes.copy()
        df["program"] = df.program.map(LABELS)
        st.dataframe(df.rename(columns=dict(program="Program", completeness_change_pp="Received",
                     timeliness_change_pp="On time", gap_change_pp="Late", min_facilities="Smallest group of facilities"))
                     .round(2), hide_index=True, width="stretch")
        st.write(f"On-time reporting fell in **{df.timeliness_change_pp.lt(0).sum()} of {len(df)}** programs shown. "
                 "Small programs can change sharply when only a few facilities change.")
        st.caption("The 100-facility cutoff is an exploratory sensitivity check. A facility may report to several programs.")
    with literature:
        st.subheader("What do DHIS2 papers mention?")
        st.write("PubMed search for DHIS2 in titles or abstracts, with publication dates from 2015 through 2024. "
                 "Counts cover words in titles and available abstracts. A mention does not show that a program worked.")
        sample = st.radio("Records to count", tables["mentions"]["sample"].unique(), horizontal=True)
        stats = tables["mentions"].query("sample == @sample")
        st.dataframe(stats.drop(columns="sample").round(1), hide_index=True, width="stretch")
        st.caption(f"{audit['outside_issue_window']} records have later journal issue years. "
                   f"{audit['without_abstract']} record lacks an abstract. Topics can overlap. "
                   "Completeness includes incompleteness. Mentorship includes mentor, mentors and mentoring.")
        term = st.selectbox("Open matching papers", list(PATTERNS))
        papers = pd.read_csv(BASE / "papers.csv")
        if sample.startswith("Issue"):
            papers = papers[papers.year.between(2015, 2024)]
        if sample == "With abstract":
            papers = papers[papers.abstract_present == 1]
        hits = papers[papers[term] == 1][["pmid", "year", "journal"]].copy()
        hits["pmid"] = "https://pubmed.ncbi.nlm.nih.gov/" + hits.pmid.astype(str) + "/"
        st.dataframe(hits, column_config={"pmid": st.column_config.LinkColumn(
            "PubMed", display_text=r"https://pubmed.ncbi.nlm.nih.gov/(\d+)/")}, hide_index=True, width="stretch")
    with methods:
        st.subheader("Rebuild the numbers")
        st.markdown(f"""**Kenya.** [Gesicho, Were and Babic (2021)]({ARTICLE}) grouped facilities by reporting performance.
We multiply each group's percentage by its facility count, add those products and divide by total facilities for that program and year.
The study used the 15th as its reporting deadline. Late equals received minus on time. Missing equals 100 minus received.

**Limits.** These are estimates from rounded averages. Facilities may have different reporting obligations.
The results describe an average facility and cannot identify individual sites, national report totals or intervention effects.

**Source credit.** Tables 3–8 adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Analysis code and research notes](https://github.com/False-Alchemist/from-reporting-to-action/tree/main/research).
The PubMed search is separate from the six selected readings and the fictional reporting demo.""")
        for file in ["clusters.csv", "papers.csv", "manifest.json", "kenya.json"]:
            st.download_button("Download " + file, (BASE / file).read_bytes(), file)
        for name, frame in tables.items():
            st.download_button("Download " + name + ".csv", frame.to_csv(index=False), name+".csv", "text/csv")
