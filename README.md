# 10Alytics Global Hackathon 2026 — Track 3: Education

## Project Title

**EduWaste and Retention Diagnostic: Quantifying the Cost of School Dropout and Learning Gaps Under SDG 12**

**Live dashboard:** https://eduwaste-retention-diagnostic.onrender.com

---

## Problem Statement

Despite large government investments in education infrastructure and materials, hundreds of millions
of children and adolescents remain out of school or complete primary school without progressing to
secondary level. This results in textbooks, school hardware, infrastructure, and budget being
underutilised — a direct violation of UN SDG 12 (Responsible Consumption and Production).

This project analyses global trends in out-of-school rates, primary-to-secondary retention, gender
enrollment gaps, and Learning-Adjusted Years of Schooling (LAYS) to identify where the largest
resource waste occurs and where targeted intervention with reusable materials and sustainability
curricula would have the greatest impact.

---



---

## Repository Structure

```
education-track-data/
├── app/
│   ├── app.py                  Plotly Dash application (three analysis pages)
│   └── assets/
│       └── style.css           Dark theme design system
├── data/
│   ├── official/               Official Education Track datasets (Our World in Data / UNESCO)
│   ├── raw/                    World Bank context datasets (region labels, spending, GDP)
│   └── processed/              Clean output tables produced by the pipeline
├── docs/
│   ├── impact_assessment.md    SDG 12 impact report with EDA findings and method notes
│   └── fig_*.png               Charts exported from the EDA notebook
├── notebooks/
│   └── 01_eda_and_insights.ipynb
├── src/
│   ├── build_master_dataset.py
│   └── _validate.py
├── .github/
│   └── workflows/
│       └── render-preview.yml  PR preview deployment workflow
├── Procfile                    gunicorn entry point for Render
├── requirements.txt
└── README.md
```

---

## Datasets

### Official Education Track Datasets (`data/official/`)

| File | Description | Source |
|---|---|---|
| `out_of_school_children.csv` | Out-of-school children, adolescents and youth (primary and secondary age), by sex | Our World in Data / UNESCO |
| `gender_edu_gap.csv` | Primary, secondary, and tertiary net enrolment rates by sex | Our World in Data / UNESCO |
| `learning_adjusted_years.csv` | Learning-Adjusted Years of Schooling (LAYS) | Our World in Data / World Bank HCI |
| `basic_edu_share.csv` | Share of population with no vs. some formal education (1820–2020) | Our World in Data |

### World Bank Context Datasets (`data/raw/`)

| File | Description | Source |
|---|---|---|
| `countries_metadata.csv` | Region labels and World Bank income groups (217 countries) | World Bank Open Data API |
| `edu_expenditure_pct_gdp.csv` | Government education expenditure (% of GDP) | World Bank Open Data API |
| `edu_spend_per_secondary_student_pct_gdppc.csv` | Government spending per secondary student (% of GDP per capita) | World Bank Open Data API |
| `gdp_per_capita_usd.csv` | GDP per capita in current USD | World Bank Open Data API |

---

## Data Pipeline

Run the cleaning and merging script to produce the three output tables:

```bash
python src/build_master_dataset.py
```

### Output Tables (`data/processed/`)

| File | Grain | Description |
|---|---|---|
| `dim_country.csv` | One row per country | Country dimension: iso3, country name, region, income group |
| `fact_edu_yearly.csv` | One row per (iso3, year) | All indicators by country and year for trend charts |
| `fact_edu_latest.csv` | One row per country | Latest available value per indicator with companion `_year` columns |

### Derived Columns

| Column | Formula | Interpretation |
|---|---|---|
| `out_of_school_total` | male + female | Total out-of-school headcount |
| `secondary_gender_gap_pp` | male − female secondary enrolment rate | Positive = more males enrolled; negative = more females |
| `primary_to_secondary_drop_pp` | avg(primary NER) − avg(secondary NER) | Enrolment gap proxy for retention pressure. Not a measured dropout rate. |
| `est_spend_per_sec_student_usd` | (spend_per_sec_pct_gdppc / 100) × gdp_per_capita_usd | Estimated annual USD spent per secondary student |

---

## Dashboard

The interactive dashboard is built with Plotly Dash and deployed on Render.

**Live URL:** https://eduwaste-retention-diagnostic.onrender.com

### Running locally

```bash
pip install -r requirements.txt
python app/app.py
# Opens on http://127.0.0.1:8050
```

### Pages

| Page | Content |
|---|---|
| Global Overview | Choropleth world map, KPI strip, out-of-school headcount by region, Sub-Saharan Africa and South Asia trend line |
| Retention and Gender Gap | Primary-to-secondary drop-off boxplot by income group, top-20 secondary gender enrollment gap |
| Spending vs. Learning | LAYS vs. education expenditure scatter with quadrant labels, high-spend/low-LAYS priority countries table |

### Deployment

The application is deployed on Render (free tier) with auto-deploy wired to the `main` branch.
Every pull request against `main` triggers a preview deployment via `.github/workflows/render-preview.yml`.

---

## Limitations and Caveats

- World Bank and UNESCO indicators have different latest reporting years across countries.
  `fact_edu_latest.csv` uses each indicator's most recent non-null value and records the
  source year in companion `_year` columns.
- `est_spend_per_sec_student_usd` is an estimate derived from two separate indicators and
  should be labelled as such in all visualisations.
- `primary_to_secondary_drop_pp` is an enrolment gap proxy, not a measured cohort
  transition rate. For countries where the primary and secondary inputs come from different
  years the figure should be treated as indicative only. See `docs/impact_assessment.md`
  for per-country data quality flags.
- Libya's gender gap figure (58.45 pp) is based on 1980 UNESCO data and should not be
  cited as a current finding. The preferred headline figure is Afghanistan (26.2 pp, 2018).
- Primary and secondary enrolment rates use Net Enrolment Rate (NER). Tertiary enrolment
  uses Gross Enrolment Ratio (GER) because UNESCO does not publish a tertiary NER. The
  tertiary GER columns are not used in any retention or gender gap calculations.
- Correlation between spending and LAYS does not imply causation. Country-level factors
  such as governance, conflict, and demographic structure are not controlled for.
- All findings refer to the most recent available year per country unless otherwise stated.

---

## Submission Checklist

Required deliverables per the 10Alytics Global Hackathon 2026 brief:

- [x] Problem statement clearly aligned with SDG 12 (`README.md` and `docs/impact_assessment.md`)
- [x] Raw and processed datasets committed (`data/official/`, `data/raw/`, `data/processed/`)
- [x] Jupyter notebook with data cleaning, EDA, and analysis (`notebooks/01_eda_and_insights.ipynb`)
- [x] Interactive dashboard deployed — Plotly Dash at https://eduwaste-retention-diagnostic.onrender.com
- [x] Working web application (functional Dash app, three analysis pages)
- [x] GitHub repository with source code, README, and project documentation
- [x] Impact assessment with evidence of waste reduction and resource optimisation findings (`docs/impact_assessment.md`)
- [ ] Final presentation (PowerPoint slides aligned with EDA findings)
- [ ] Demo video (MP4 / MOV / MKV, strictly under 10 MB, recorded from the live dashboard)
- [ ] Repository visibility switched from Private to Public before final submission

---

## License and Attribution

Data sourced from Our World in Data (ourworldindata.org) and the World Bank Open Data platform
(data.worldbank.org), both published under Creative Commons Attribution licences. All derived
outputs and analysis are original work by this team for the 10Alytics Global Hackathon 2026.
