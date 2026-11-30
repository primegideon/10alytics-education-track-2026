# 10Alytics Global Hackathon 2026 — Track 3: Education

## Project Title

**EduWaste and Retention Diagnostic: Quantifying the Cost of School Dropout and Learning Gaps Under SDG 12**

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

## Team

- Analyst 1: Data cleaning, merging, star-schema pipeline, and EDA
- Analyst 2: Power BI dashboard, impact assessment, pitch deck, and demo video

---

## Repository Structure

```
education-track-data/
├── data/
│   ├── official/           Official Education Track datasets (Our World in Data / UNESCO)
│   ├── raw/                World Bank context datasets (region labels, spending, GDP)
│   └── processed/          Clean, Power BI-ready output tables produced by the pipeline
├── docs/
│   ├── implementation_plan.md
│   ├── impact_assessment.md
│   ├── pitch_outline.md
│   └── fig_*.png           Charts exported from the EDA notebook
├── notebooks/
│   └── 01_eda_and_insights.ipynb
├── powerbi/
│   └── education_waste_dashboard.pbix
├── src/
│   ├── build_master_dataset.py
│   └── _validate.py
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
| `basic_edu_share.csv` | Share of population with no vs. some formal education (1820-2020) | Our World in Data |

### World Bank Context Datasets (`data/raw/`)

| File | Description | Source |
|---|---|---|
| `countries_metadata.csv` | Region labels and World Bank income groups (217 countries) | World Bank Open Data API |
| `edu_expenditure_pct_gdp.csv` | Government education expenditure (% of GDP) | World Bank Open Data API |
| `edu_spend_per_secondary_student_pct_gdppc.csv` | Government spending per secondary student (% of GDP per capita) | World Bank Open Data API |
| `gdp_per_capita_usd.csv` | GDP per capita in current USD | World Bank Open Data API |

---

## Data Pipeline

Run the cleaning and merging script to produce the three Power BI-ready tables:

```bash
python src/build_master_dataset.py
```

### Output Tables (`data/processed/`)

| File | Grain | Description |
|---|---|---|
| `dim_country.csv` | One row per country | Country dimension: iso3, country name, region, income group |
| `fact_edu_yearly.csv` | One row per (iso3, year) | All indicators by country and year for trend charts |
| `fact_edu_latest.csv` | One row per country | Latest available value per indicator, with companion `_year` columns |

### Derived Columns

| Column | Formula | Interpretation |
|---|---|---|
| `out_of_school_total` | male + female | Total out-of-school headcount |
| `secondary_gender_gap_pp` | male - female secondary enrolment rate | Positive = more males enrolled; negative = more females |
| `primary_to_secondary_drop_pp` | avg(primary NER) - avg(secondary NER) | **Enrolment gap proxy** for retention pressure. Not a measured dropout rate — requires contemporaneous inputs to be reliable. |
| `est_spend_per_sec_student_usd` | (spend_per_sec_pct_gdppc / 100) * gdp_per_capita_usd | Estimated annual USD spent per secondary student. Computed at the yearly level (same-year inputs); latest year-consistent value surfaced in snapshot. |

---

## Power BI Data Model

Load `dim_country.csv`, `fact_edu_yearly.csv`, and `fact_edu_latest.csv` into Power BI Desktop.

**Relationships:**

| From | To | Cardinality | Active |
|---|---|---|---|
| `fact_edu_yearly[iso3]` | `dim_country[iso3]` | Many to one | Yes |
| `fact_edu_latest[iso3]` | `dim_country[iso3]` | Many to one | Yes |

Do not create a direct relationship between `fact_edu_yearly` and `fact_edu_latest` as both
link to the same dimension.

---

## Limitations and Caveats

- World Bank and UNESCO indicators have different latest reporting years across countries.
  `fact_edu_latest.csv` uses each indicator's most recent non-null value and records the
  source year in companion `_year` columns. Every Power BI chart should display the data
  source and year range.
- `est_spend_per_sec_student_usd` is an estimate derived from two separate indicators and
  should be labelled as such in all visualisations. It is computed at the yearly level
  (both inputs matched to the same year row), so it is not a cross-year mix.
- `primary_to_secondary_drop_pp` is an **enrolment gap proxy**, not a measured cohort
  transition rate. For countries where the primary and secondary inputs come from different
  years (e.g. Kiribati, Zambia), the figure should be treated as indicative only. See
  `docs/impact_assessment.md` for per-country data quality flags.
- **Libya's gender gap figure (58.45 pp) is based on 1980 UNESCO data** and should not
  be cited as a current finding. The chart includes it for completeness but the preferred
  headline figure is Afghanistan (26.2 pp, 2018).
- Primary and secondary enrolment rates use **Net Enrolment Rate (NER)**; tertiary
  enrolment uses **Gross Enrolment Ratio (GER)** because UNESCO does not publish a
  tertiary NER. The tertiary GER columns are not used in any retention or gender gap
  calculations in this project.
- Correlation between spending and LAYS does not imply causation. Country-level factors
  such as governance, conflict, and demographic structure are not controlled for.
- All findings refer to the **most recent available year per country** unless otherwise stated.
  Where LAYS data extends only to 2020, comparisons with 2023 spending figures should note
  the gap.

---

## Submission Checklist

- [x] `src/build_master_dataset.py` runs without errors
- [x] `data/processed/` contains the three clean output tables
- [x] `notebooks/01_eda_and_insights.ipynb` executes cleanly end-to-end
- [ ] `powerbi/education_waste_dashboard.pbix` opens in Power BI Desktop
- [x] `docs/impact_assessment.md` documents SDG 12 impact numbers with method notes
- [ ] `docs/pitch_outline.md` matches the final PowerPoint slide deck
- [ ] Demo video is recorded and compressed to strictly under 10 MB (.mp4)
- [ ] Final commit pushed to `main` branch on GitHub

---

## License and Attribution

Data sourced from Our World in Data (ourworldindata.org) and the World Bank Open Data platform
(data.worldbank.org), both published under Creative Commons Attribution licences. All derived
outputs and analysis are original work by this team for the 10Alytics Global Hackathon 2026.
