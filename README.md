# EduWaste & Retention Diagnostic

> Quantifying the cost of school dropout, learning gaps, and education resource waste under **UN SDG 12** — built for the 10Alytics Global Hackathon 2026 (Track 3: Education).

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Render-brightgreen?style=flat-square)](https://eduwaste-retention-diagnostic.onrender.com)
[![Data: UNESCO / World Bank](https://img.shields.io/badge/Data-UNESCO%20%2F%20World%20Bank-orange?style=flat-square)](https://ourworldindata.org/)
[![10Alytics Hackathon 2026](https://img.shields.io/badge/10Alytics-Global%20Hackathon%202026-red?style=flat-square)](https://10alytics.io/)

---

## Overview

Governments spend heavily on education, yet **178.2 million** children and adolescents remain out of school. Textbooks, classrooms, and hardware procured for missing or departing learners go unused — a responsible consumption and production failure under **UN SDG 12**, not just an access problem.

This repository merges four UNESCO education datasets with four World Bank context indicators into a star-schema dataset (`217` countries) powering a three-page interactive Plotly Dash web application:

- **Global Overview:** Choropleth world map, KPI strip, regional out-of-school totals, and 2000–2019 focus-region trends.
- **Retention & Gender Gap:** Primary-to-secondary enrolment drop-off by income group and top-20 secondary gender gaps.
- **Spending vs. Learning:** LAYS vs. education expenditure (`% GDP`) scatter with quadrant medians and a priority table of high-spend / low-LAYS systems.

**Resources:** [Live Dashboard](https://eduwaste-retention-diagnostic.onrender.com) | [Impact Assessment](docs/impact_assessment.md) | [Pitch Deck (PDF)](docs/EduWaste%20%26%20Retention%20Diagnostic.pdf)

---

## Key Findings

- **75.1% geographic concentration:** `133.9M` of the `178.2M` out-of-school children globally are in Sub-Saharan Africa (`61.2M`) and South Asia (`72.7M`), where estimated annual secondary spending runs `$340–$435 USD` per student.
- **Steep retention cliffs:** Median primary-to-secondary enrolment drop-off in low-income countries is `43.3 pp` (reaching `72.2 pp` in Mozambique), vs. `4.6 pp` in high-income countries.
- **Spending does not guarantee learning:** Education expenditure (`% GDP`) has near-zero correlation with Learning-Adjusted Years of Schooling (`r = 0.121`). `34` countries sit in the high-spend / low-LAYS quadrant.
- **Gender exclusion compounds waste:** Secondary gender enrollment gaps reach `26.2 pp` in Afghanistan (2018).

| Out-of-School Children by Region | Spending (% GDP) vs. LAYS |
|---|---|
| ![Out-of-School Children by Region](docs/fig_oos_by_region.png) | ![LAYS vs Education Spending](docs/fig_lays_vs_spending.png) |

---

## Quick Start

```bash
pip install -r requirements.txt
python src/build_master_dataset.py   # rebuild star-schema CSVs in data/processed/
python src/_validate.py              # run data integrity checks
python app/app.py                    # start local Dash server on http://127.0.0.1:8050
```

---

## Repository Structure

```text
├── app/
│   ├── app.py                     Plotly Dash application (3 pages)
│   └── assets/style.css           Dark-theme responsive stylesheet
├── data/
│   ├── official/                  UNESCO / Our World in Data education datasets
│   ├── raw/                       World Bank context indicators (region, GDP, spending)
│   └── processed/                 Star-schema outputs (dim_country, fact_edu_yearly, fact_edu_latest)
├── docs/
│   ├── impact_assessment.md       Full SDG 12 findings, tables, and methodology
│   ├── EduWaste & Retention Diagnostic.pdf
│   └── fig_*.png                  EDA figures exported from notebook
├── notebooks/
│   └── 01_eda_and_insights.ipynb  Exploratory analysis and chart generation
├── src/
│   ├── build_master_dataset.py    ETL pipeline and derived metrics
│   └── _validate.py               Automated QA checks
├── Procfile                       Gunicorn entry point for Render
└── requirements.txt
```

---

## Methodology & Limitations

- **Latest-year alignment:** `fact_edu_latest.csv` takes each indicator's most recent non-null observation per country; reporting years are preserved in companion `_year` columns.
- **Derived proxies:** `primary_to_secondary_drop_pp` is an enrolment gap proxy (`avg primary NER - avg secondary NER`), not a longitudinal cohort transition rate. `est_spend_per_sec_student_usd` is an approximation from same-year `% GDP per capita` and `GDP per capita USD` indicators.
- **Outliers & causality:** Libya's `58.45 pp` secondary gender gap derives from 1980 UNESCO data and is excluded from policy recommendations. Correlation between spending and LAYS does not imply causation. Full details in [docs/impact_assessment.md](docs/impact_assessment.md).

---

## Attribution

Data sourced from [Our World in Data](https://ourworldindata.org/) (UNESCO UIS & World Bank HCI) and [World Bank Open Data](https://data.worldbank.org/) under Creative Commons Attribution licenses.
