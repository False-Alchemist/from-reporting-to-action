# From Reporting to Action

**Fewer late reports can hide more missing reports.** This project uses published Kenyan health reporting data to show how that happens. It also analyzes 214 PubMed records and offers a separate practice dashboard with fictional reports.

[Read the research](research/README.md) · [Open the notebook in Colab](https://colab.research.google.com/github/False-Alchemist/from-reporting-to-action/blob/main/research/explore.ipynb) · [Explore the results](research/results) · [See the synthetic demo](docs/demo.md)

![Streamlit research dashboard showing the HIV testing and counselling reporting trend](docs/research.png)

## What the data showed

On-time reporting fell across all six HIV programs from 2016 to 2018. In five, the share arriving late fell too. For HIV testing and counselling, the average facility's late share fell from **7.1% to 4.0%**, while the missing share rose from **6.2% to 28.7%**.

A reporting team should check how many reports arrived before treating fewer delays as an improvement. These are historical estimates reconstructed from [published group averages](https://pmc.ncbi.nlm.nih.gov/articles/PMC7789797/#Tab3). The facilities represented can change each year. The study cannot tell us why rates changed or whether feedback or mentoring worked.

## Run it

From the repository root on macOS or Linux with Python 3.12 and venv, launch the Streamlit app with one command.

```sh
./run.sh
```

Open [localhost:8501](http://localhost:8501). Choose **Research findings** to inspect the published data or **Synthetic reporting demo** to practice following up on missed deadlines. The first install needs internet. Both views work from saved files. On Windows use `py -3.12 -m pip install -r requirements.txt` then `py -3.12 -m streamlit run app.py`.

## Reproduce the research

| Task | Command |
| --- | --- |
| Rebuild results, cross-check them in SQLite and run tests | `./reproduce.sh` |
| Fetch fresh data from Europe PMC and PubMed, replacing snapshots | `./reproduce.sh --refresh` |
| Run tests after setup | `.venv/bin/python -m unittest discover -s tests -v` |

The [research workflow](research/) starts with published tables and PubMed E-utilities. It validates IDs, group counts, percentage bounds and file checksums before computing results. It produces 46 program-year estimates, a comparison across six programs and three versions of the literature counts. [The methods](research/README.md) explain every calculation and the limits of the data.

The [practice workflow](docs/demo.md) uses 36 fictional submissions, separate reporting rules and six selected readings. Each flag links to relevant papers by PMID. The suggested responses are examples. Patient data, identifiable facility records and credentials are excluded.

## Streamlit hosting

[Deploy this app on Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=False-Alchemist%2Ffrom-reporting-to-action&branch=main&mainModule=app.py) using branch `main`, entry point `app.py` and Python 3.12. No secrets are needed.
