# EduWaste and Retention Diagnostic

**Quantifying the Cost of School Dropout and Learning Gaps Under SDG 12**

10Alytics Global Hackathon 2026 — Track 3: Education

Live dashboard: https://eduwaste-retention-diagnostic.onrender.com

---

## Overview

Despite sustained government investment in education infrastructure and materials, 178 million children and adolescents remain out of school globally. This project analyses where that investment fails to reach students — through dropout, gender-based exclusion, and low learning efficiency — and quantifies the resulting resource waste as a problem of responsible consumption and production under UN SDG 12.

The analysis covers four dimensions: out-of-school headcount by region and country, primary-to-secondary retention gaps, secondary gender enrollment gaps, and Learning-Adjusted Years of Schooling (LAYS) relative to education expenditure.

---

## Repository Structure

```
education-track-data/
├── app/
│   ├── app.py                  Plotly Dash application (three analysis pages)
│   └── assets/
│       └── style.css           Dark theme stylesheet
├── data/
│   ├── official/               Official Education Track datasets (Our World in Data / UNESCO)
│   ├── raw/                    World Bank context datasets (region labels, spending, GDP)
│   └── processed/              Output tables produced by the data pipeline
├── docs/
│   ├── impact_assessment.md    SDG 12 impact findings and methodology notes
│   └── fig_*.png               Charts exported from the EDA notebook
├── notebooks/
│   └── 01_eda_and_insights.ipynb
├── src/
│   ├── build_master_dataset.py Data cleaning and merging pipeline
│   └── _validate.py            Output validation checks
├── Procfile                    gunicorn entry point for Render
├── requirements.txt
└── README.md
```

---

## Data Sources

### Official Education Track Datasets (`data/official/`)

| File | Description | Source |
|---|---|---|
| `out_of_school_children.csv` | Out-of-school children, adolescents and youth by sex | Our World in Data / UNESCO |
| `gender_edu_gap.csv` | Primary, secondary, and tertiary net enrolment rates by sex | Our World in Data / UNESCO |
| `learning_adjusted_years.csv` | Learning-Adjusted Years of Schooling (LAYS) | Our World in Data / World Bank HCI |
| `basic_edu_share.csv` | Share of population with no formal education vs. some formal education (1820–2020) | Our World in Data |

### World Bank Context Datasets (`data/raw/`)

| File | Description | Source |
|---|---|---|
| `countries_metadata.csv` | Region labels and income groups (217 countries) | World Bank Open Data |
| `edu_expenditure_pct_gdp.csv` | Government education expenditure as a percentage of GDP | World Bank Open Data |
| `edu_spend_per_secondary_student_pct_gdppc.csv` | Government spending per secondary student as a percentage of GDP per capita | World Bank Open Data |
| `gdp_per_capita_usd.csv` | GDP per capita in current USD | World Bank Open Data |

---

## Data Pipeline

```bash
python src/build_master_dataset.py
```

Produces three output tables in `data/processed/`:

| File | Grain | Description |
|---|---|---|
| `dim_country.csv` | One row per country | Country dimension: ISO3 code, name, region, income group |
| `fact_edu_yearly.csv` | One row per (ISO3, year) | All indicators by country and year |
| `fact_edu_latest.csv` | One row per country | Latest available value per indicator with companion `_year` columns |

### Derived Columns

| Column | Formula | Notes |
|---|---|---|
| `out_of_school_total` | male + female | Total out-of-school headcount |
| `secondary_gender_gap_pp` | male NER − female NER (secondary) | Positive = more males enrolled |
| `primary_to_secondary_drop_pp` | avg(primary NER) − avg(secondary NER) | Enrolment gap proxy; not a measured cohort transition rate |
| `est_spend_per_sec_student_usd` | (spend_per_sec_pct_gdppc / 100) × gdp_per_capita_usd | Approximation; labelled as such in all visualisations |

---

## Dashboard

Built with Plotly Dash and deployed on Render.

**Live URL:** https://eduwaste-retention-diagnostic.onrender.com

### Running locally

```bash
pip install -r requirements.txt
python app/app.py
```

Runs on http://127.0.0.1:8050.

### Pages

| Page | Content |
|---|---|
| Global Overview | Choropleth world map, KPI strip, out-of-school headcount by region, Sub-Saharan Africa and South Asia trend line (2000–2019) |
| Retention and Gender Gap | Primary-to-secondary drop-off boxplot by income group, top-20 secondary gender enrollment gap chart |
| Spending vs. Learning | LAYS vs. education expenditure scatter with quadrant medians, high-spend/low-LAYS priority countries table |

---

## Limitations

- UNESCO and World Bank indicators have different latest reporting years across countries. `fact_edu_latest.csv` uses each indicator's most recent non-null value; the source year is recorded in companion `_year` columns.
- `est_spend_per_sec_student_usd` is derived from two separate indicators and should not be treated as an official expenditure figure.
- `primary_to_secondary_drop_pp` is an enrolment gap proxy, not a measured cohort transition rate. Where primary and secondary inputs derive from different years the figure is indicative only.
- Libya's secondary gender gap figure (58.45 pp) derives from 1980 UNESCO data and does not reflect current conditions. The preferred headline figure is Afghanistan (26.2 pp, 2018).
- Correlation between education spending and LAYS does not imply causation. Country-level factors including governance quality, conflict, and demographic structure are not controlled for.

---

## License and Attribution

Data sourced from Our World in Data (ourworldindata.org) and the World Bank Open Data platform (data.worldbank.org), both published under Creative Commons Attribution licences. All derived outputs and analysis are original work produced for the 10Alytics Global Hackathon 2026.
