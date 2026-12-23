# Can fewer late reports hide a decline in reporting?

This is a descriptive secondary analysis of published Kenyan DHIS2 results, accompanied by a separate PubMed study of the words used in DHIS2 research. It uses no patient records or identifiable facilities. No synthetic rows enter either analysis.

## Findings

Between 2016 and 2018, average on-time reporting fell in all six programs. In five, the late share also fell. For HIV testing and counselling, a smaller late share coincided with a much bigger missing share.

| Year | Facilities in the table | Received | On time | Late | Missing |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2016 | 6,032 | 93.77% | 86.69% | 7.08% | 6.23% |
| 2017 | 6,343 | 87.67% | 78.07% | 9.60% | 12.33% |
| 2018 | 6,662 | 71.28% | 67.24% | 4.04% | 28.72% |

Read each row as an average of facility percentages. Received includes late reports. On time, late and missing sum to 100% before rounding.

**Why it matters.** A team tracking late submissions alone could interpret the change from 7.08% to 4.04% as progress. Checking missing reports first would reveal a different problem. An operational review could start by checking expected reporting units, data transfers and receipts before choosing a response. This study cannot tell which of those checks would explain the pattern.

### Changes from 2016 to 2018 in percentage points

| Program | Received | On time | Late |
| --- | ---: | ---: | ---: |
| Blood safety (BS) | −6.58 | −12.50 | +5.92 |
| Care and treatment (CRT) | −27.25 | −17.97 | −9.28 |
| HIV testing and counselling (HTC) | −22.48 | −19.44 | −3.04 |
| Post-exposure prophylaxis (PEP) | −23.00 | −20.57 | −2.43 |
| Prevention of mother-to-child transmission (PMTCT) | −22.70 | −17.86 | −4.84 |
| Voluntary medical male circumcision (VMMC) | −23.99 | −19.25 | −4.74 |

[Full annual series](results/annual.csv) · [Comparison to four decimals](results/changes.csv) · [Source cells](snapshot/clusters.csv)

**Sensitivity.** The original paper discusses 2016–2018, so these endpoints are exploratory. Starting in 2015 also gives six declines in timeliness. Starting in 2014 gives five because VMMC rises. Blood safety has only 13 facilities in 2018. Restricting to programs with at least 100 facilities in every year from 2016 through 2018 removes BS and VMMC. All four remaining programs still show both lower on-time rates and smaller late shares. The 100-facility cutoff is a stability check, not a policy threshold.

## How the estimates were made

1. [kenya.py](kenya.py) fetches the open article XML from Europe PMC and reads Tables 3–8. Four groups per program-year yield 184 rows. BS and VMMC start in 2012. Other series begin in 2011. Absent years stay absent.
2. [analyze.py](analyze.py) checks the snapshot checksum, group keys, counts and percentage bounds. It keeps all four groups, including the authors' outlier category. Three zero-size groups have zero weight.
3. For each measure, multiply each published group percentage by its facility count. Sum the products and divide by the total facilities in that program-year. For HTC in 2018, the received estimate is (3403 × 88.48 + 1334 × 52.68 + 899 × 26.87 + 1026 × 77.35) / 6662 = 71.28%.
4. The study defines both rates over expected reports and uses the 15th as the deadline. Subtract on-time from received to estimate late. Subtract received from 100 for missing. Subtract 2016 from 2018 before rounding.
5. [check.sql](check.sql) repeats the weighted calculations using SQLite. [verify.py](verify.py) compares them with the saved pandas outputs. See the [audit](results/audit.json) and [tests](../tests/test_research.py).

**Limits.** This reconstruction treats the authors' rounded group percentages as means. A facility with fewer obligations has the same weight as one with more obligations. National report counts cannot be recovered. Group membership, the reporting population and obligations may change. The same facility can appear in several programs or years. There is no matched cohort, comparison arm, raw variance or intervention assignment here. No significance tests, causal claims or current performance estimates follow from these tables.

**Source and reuse.** Adapted by extracting, restructuring and weighting Tables 3–8 from Gesicho MB, Were MC and Babic A (2021), [Evaluating performance of health care facilities at meeting HIV-indicator reporting requirements in Kenya](https://doi.org/10.1186/s12911-020-01367-9), BMC Medical Informatics and Decision Making 21, 6. [PMID 33407380](https://pubmed.ncbi.nlm.nih.gov/33407380/) · [Original tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC7789797/#Tab3) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reconstructed changes are this project's calculations.

## Separate PubMed analysis

How often do DHIS2 records use the language of reporting quality or support? [collect.py](collect.py) ran ESearch for `DHIS2[tiab] AND 2015:2024[dp]`. EFetch retrieved all 214 unique hits in batches of up to 40. The program rejects incomplete batches and retries transient transport failures with increasing waits. It reads the article title and abstract in memory and saves only PMID, journal, issue year, abstract availability and binary indicators. The snapshot omits titles because some name individual facilities.

| Word family | All 214 | Issue years 2015–2024 only (210) |
| --- | ---: | ---: |
| Completeness or incompleteness | 48 (22.4%) | 47 (22.4%) |
| Timeliness | 35 (16.4%) | 33 (15.7%) |
| Feedback | 17 (7.9%) | 17 (8.1%) |
| Mentor, mentors, mentoring or mentorship | 5 (2.3%) | 5 (2.4%) |

The rank order holds when excluding four later issue years or one record without an abstract. PubMed publication-date matching and journal issue year can differ. Records can mention several terms. Each family counts once per PMID, regardless of repetitions. Matching ignores case and uses whole words. For instance, “timely” is missed and “feedback” can refer to technical feedback. PubMed title/abstract searches can also match keywords. This is a language count in one search, not an estimate of how often interventions are used, studied or successful.

[Search, PMIDs, patterns and hashes](snapshot/manifest.json) · [Article-level flags](snapshot/papers.csv) · [Sensitivity results](results/mentions.csv) · [NCBI terms](https://www.ncbi.nlm.nih.gov/home/about/policies/)

## Reproduce and audit

Run `./reproduce.sh` from the repository root. After dependency installation, the computation runs offline. Run `./reproduce.sh --refresh` on a separate branch to replace the public snapshots and regenerate results. The study XML and search have separate timestamped manifests. Each source updates separately. Review file differences, rerun the notebook and update narrative findings before merging. Indexing and article corrections can change the live results. Raw abstracts are deliberately excluded, so rechecking textual matches requires EFetch.

Use [explore.ipynb](explore.ipynb) for the step-by-step analysis. The notebook needs Python 3.12 and pandas, plus a Jupyter kernel or Colab. No API key is required. Both the notebook and Streamlit use the same analysis functions. The six manually selected papers in the demo are a separate reading list.
