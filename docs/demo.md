# Synthetic reporting demo

A Streamlit demo for a monthly reporting review. Pick a month, see which reports need attention, and open the PubMed papers behind the design choices.

**All submissions and reporting units are fictional.** The app measures report receipt and timing only. It cannot estimate the effects of feedback, mentorship or any other intervention. There are no patient records, real facility identifiers, credentials or live DHIS2 connections.

![March reporting dashboard showing two missing and two late synthetic reports](dashboard.png)

## Run locally

From the repository root on macOS or Linux with Python 3.12 and venv available, run

```sh
./run.sh
```

This creates a local virtual environment, installs Streamlit and launches the app at [localhost:8501](http://localhost:8501). The first install needs internet access. Both CSVs are included, so the app can read them offline. PubMed links and citation refreshes require internet access.

On Windows PowerShell use `py -3.12 -m venv .venv; .venv\Scripts\python -m pip install -r requirements.txt; .venv\Scripts\python -m streamlit run app.py`.

After launch select **Synthetic reporting demo**.

## Try a reporting review

In March, 10 of 12 reports arrived and eight arrived on time. Choose **Missing** to see the two outstanding reports. Demo 09 also missed February, so the suggestion includes an optional walkthrough. Filtering the list leaves the monthly denominators unchanged.

[Demo data](../data/synthetic_reports.csv) contains one expected monthly return per invented unit, including a row with an empty receipt date for each missing return. Run `python3 demo.py` to regenerate all 36 rows deterministically. The schema illustrates DHIS2-style aggregate reporting and is not a DHIS2 import format.

The snapshot closes at the end of 12 April 2025. Each return is due on the fifth day of the following month. These are local demo rules. Duplicate unit-month pairs raise an error. Only expectations due by the snapshot count.

| Measure | Definition |
| --- | --- |
| Missing | No receipt by snapshot close, including a receipt dated later than the snapshot |
| Late | Received after the due date and by snapshot close |
| On time | Received on or before the due date |
| Completeness | All received, including late, divided by all due |
| Timeliness | On-time receipts divided by all due |

Both rates are undefined when nothing is due. Days late stop at receipt. Days overdue for a missing return run to snapshot close. The app rounds percentages to whole numbers.

## Published evidence and its limits

The [evidence table](../data/evidence.csv) is a curated reading list of six publications. It includes first author, year, journal, title, PMID, link, search query, retrieval date and an editorial relevance note. The notes are interpretations. This selection is not a systematic review.

I used PubMed ESearch with the queries below and selected two records per topic from the first 20 results, prioritizing direct reporting examples, reviews of feedback design and qualitative perspectives on mentorship. Search rankings can change. [evidence.py](../evidence.py) freezes the selected PMIDs so a refresh retrieves the same papers.

| Discovery query | How the demo uses the literature |
| --- | --- |
| `DHIS2 AND timeliness AND Kenya` | Separate receipt from punctuality and look across periods. |
| `audit feedback AND actionable AND Ivers` | For missing returns, check the log and agree on a submission date. For late returns, review the delay and set a target. |
| `"clinical mentorship" AND Rwanda` | For any previous missing or late return in the available history, offer optional coaching. These studies concern clinical practice, so the connection to reporting is indirect. |

A flag alone cannot establish why a report was delayed or whether anyone needs training. The deadline, repeat rule and suggested actions are illustrative choices. The publications provide context and do not validate the rules.

## Reproduce and test

```sh
python3 evidence.py
python3 demo.py
python3 -m unittest discover -s tests -v
```

The first command makes one [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) EFetch request for public citation metadata. It checks IDs and required fields before replacing the table. The UTC retrieval date changes on refresh and PubMed may revise metadata. Keep the committed CSV for the original snapshot. The other commands and tests use only the Python standard library and run offline.
