# EduWaste and Retention Diagnostic

> Quantifying the Cost of School Dropout and Learning Gaps Under SDG 12

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Render-brightgreen?style=flat-square)](https://eduwaste-retention-diagnostic.onrender.com)
[![Data: UNESCO / World Bank](https://img.shields.io/badge/Data-UNESCO%20%2F%20World%20Bank-orange?style=flat-square)](https://ourworldindata.org/)
[![10Alytics Hackathon 2026](https://img.shields.io/badge/10Alytics-Global%20Hackathon%202026-red?style=flat-square)](https://10alytics.io/)

---

## Problem Statement

Governments spend heavily on education, yet 178 million children and adolescents never make it past primary school. The textbooks, classrooms, and hardware procured for them go unused — a responsible consumption and production failure under **UN SDG 12**, not just an access problem. 75% of these children are concentrated in Sub-Saharan Africa and South Asia, regions where per-student spending already runs between $340 and $435 USD annually.

---

## Objectives

- Quantify the scale of out-of-school participation globally and by region
- Identify where primary-to-secondary retention gaps are largest and why
- Measure secondary gender enrollment gaps and their SDG 12 compounding effect
- Assess whether education spending translates to learning outcomes (LAYS)
- Surface the highest-priority countries for resource efficiency intervention

---

## Proposed Solution

A data pipeline merging four UNESCO education datasets with four World Bank context indicators, producing a clean star-schema model and an interactive three-page Plotly Dash dashboard deployed on Render. The dashboard lets policymakers and analysts explore dropout, gender gaps, and spending efficiency across all countries and income groups in one place.

**Live dashboard:** https://eduwaste-retention-diagnostic.onrender.com

---

## Repository Structure

```
education-track-data/
├── app/
│   ├── app.py                  Plotly Dash application (three analysis pages)
│   └── assets/
│       └── style.css           Dark theme stylesheet
├── data/
│   ├── official/               Official Education Track datasets (UNESCO / Our World in Data)
│   ├── raw/                    World Bank context datasets (region labels, spending, GDP)
│   └── processed/              Output tables produced by the data pipeline
├── docs/
│   ├── impact_assessment.md    SDG 12 impact findings and methodology notes
│   ├── EduWaste & Retention Diagnostic.pdf   Pitch deck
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
| `basic_edu_share.csv` | Share of population with no formal education vs. some (1820–2020) | Our World in Data |

### World Bank Context Datasets (`data/raw/`)

| File | Description | Source |
|---|---|---|
| `countries_metadata.csv` | Region labels and income groups (217 countries) | World Bank Open Data |
| `edu_expenditure_pct_gdp.csv` | Government education expenditure as a percentage of GDP | World Bank Open Data |
| `edu_spend_per_secondary_student_pct_gdppc.csv` | Government spending per secondary student (% of GDP per capita) | World Bank Open Data |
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

Built with Plotly Dash, deployed on Render.

**Live URL:** https://eduwaste-retention-diagnostic.onrender.com

### Running Locally

```bash
pip install -r requirements.txt
python app/app.py
```

### Pages

| Page | Content |
|---|---|
| Global Overview | Choropleth world map, KPI strip, out-of-school headcount by region, Sub-Saharan Africa and South Asia trend line (2000–2019) |
| Retention and Gender Gap | Primary-to-secondary drop-off boxplot by income group, top-20 secondary gender enrollment gap chart |
| Spending vs. Learning | LAYS vs. education expenditure scatter with quadrant medians, high-spend/low-LAYS priority countries table |

---

## Key Findings

- **178.2 million** children are out of school globally; 75.1% are in Sub-Saharan Africa and South Asia.
- Median primary-to-secondary drop-off in low-income countries is **43.3 pp** — Mozambique reaches 72.2 pp.
- Pearson r between education spending (% GDP) and LAYS is **0.121** — more spending alone does not produce better outcomes.
- **34 countries** sit in the high-spend / low-LAYS quadrant, the highest-priority targets for resource efficiency reform.
- Secondary gender enrollment gaps reach **26.2 pp** in Afghanistan (2018).

---

## Limitations

- UNESCO and World Bank indicators have different latest reporting years across countries. `fact_edu_latest.csv` uses each indicator's most recent non-null value; source years are in companion `_year` columns.
- `est_spend_per_sec_student_usd` is derived from two separate indicators and should not be treated as an official expenditure figure.
- `primary_to_secondary_drop_pp` is an enrolment gap proxy, not a measured cohort transition rate.
- Libya's secondary gender gap figure (58.45 pp) derives from 1980 UNESCO data and does not reflect current conditions.
- Correlation between education spending and LAYS does not imply causation.

---

## License and Attribution

Data sourced from [Our World in Data](https://ourworldindata.org) and the [World Bank Open Data](https://data.worldbank.org) platform, both published under Creative Commons Attribution licences. All derived outputs and analysis are original work produced for the 10Alytics Global Hackathon 2026.
