# Track 3 (Education): Project Implementation Plan

## Goal

Build a data analytics solution for the **10Alytics Global Hackathon 2026 (Track 3: Education)** using **Power BI** and **Python**.

The project connects **school dropouts, gender enrollment gaps, and Learning-Adjusted Years of Schooling (LAYS)** to **UN SDG 12 (Responsible Consumption and Production)**. It shows where education budgets and physical learning materials (textbooks, hardware, infrastructure) are underutilized, and where retention support and reusable learning materials can create the highest impact.

---

## Datasets Used

All datasets live in the shared Google Drive folder and GitHub repository (`data/official/` and `data/raw/`):

1. **Official Education Track Datasets** (`official/`):
   - `out_of_school_children.csv`: Headcount of out-of-school children and youth (primary and secondary), split by male and female.
   - `gender_edu_gap.csv`: Primary, secondary, and tertiary enrollment rates, split by male and female.
   - `learning_adjusted_years.csv`: Learning-Adjusted Years of Schooling (LAYS).
   - `basic_edu_share.csv`: Share of population with no formal education vs. some formal education.
2. **World Bank Context Datasets** (joined by ISO3 country code and year):
   - `countries_metadata.csv`: Region labels (such as Sub-Saharan Africa and South Asia) and income groups.
   - `edu_expenditure_pct_gdp.csv`: Government spending on education (% of GDP).
   - `edu_spend_per_secondary_student_pct_gdppc.csv`: Spending per secondary student (% of GDP per capita).
   - `gdp_per_capita_usd.csv`: GDP per capita (USD).

> [!NOTE]
> World Bank and Our World in Data indicators have different latest reporting years across countries (for example, LAYS runs up to 2020 and secondary enrollment up to 2019). The cleaning script will create both a multi-year table and a latest-available snapshot table so no country appears blank in Power BI.

---

## Team Work Split (2 Data Analysts)

1. **Analyst 1 — Data Cleaning, Star Schema, and Analysis:**
   - Merge the 4 official CSVs with World Bank region and spending tables.
   - Produce clean CSVs ready for Power BI relationships (`dim_country`, `fact_edu_yearly`, `fact_edu_latest`).
   - Run exploratory analysis to calculate out-of-school totals, primary-to-secondary drop-off, gender gaps, spending vs. LAYS efficiency, and impact numbers.
2. **Analyst 2 — Power BI Dashboard, Pitch Deck, and Demo Video:**
   - Build the interactive Power BI report (`.pbix`) from the clean star-schema CSVs.
   - Document method notes and caveats clearly on-screen.
   - Prepare the PowerPoint slides and record a demo video under 10 MB.

---

## Proposed Work

### 1. Data Preparation (`src/build_master_dataset.py`)

- Standardize country codes (`iso3`) and clean region text.
- Output `data/processed/dim_country.csv` (one row per country with region and income group).
- Output `data/processed/fact_edu_yearly.csv` (country-by-year panel for trend charts).
- Output `data/processed/fact_edu_latest.csv` (one row per country using each indicator's most recent non-null value, plus year columns for transparency).
- Add simple derived columns:
  - `out_of_school_total` (male + female headcount)
  - `secondary_gender_gap_pp` (male minus female secondary net enrollment)
  - `primary_to_secondary_drop_pp` (average primary net enrollment minus average secondary net enrollment)
  - `est_spend_per_sec_student_usd` (spending per secondary student in USD)

### 2. Analysis Notebook (`notebooks/01_eda_and_insights.ipynb`)

- Summarize key findings for Sub-Saharan Africa, South Asia, and global income groups.
- Compare education spending against LAYS and secondary retention to identify high-waste vs. high-efficiency countries.

### 3. Power BI Dashboard (`powerbi/education_waste_dashboard.pbix`)

Three focused pages:

1. **Global and Regional Overview:** Out-of-school headcounts, LAYS, and primary-to-secondary drop-off by region and income group.
2. **Gender and Retention Gaps:** Male vs. female enrollment and out-of-school gaps across primary and secondary levels.
3. **Spending and SDG 12 Resource Efficiency:** Education spending vs. LAYS and retention, highlighting priority countries for reusable materials and sustainability curricula.

### 4. Submission Package

- `README.md`: Project overview, data sources, setup steps, and limitations.
- `docs/impact_assessment.md`: Summary of estimated budget and material waste reduction opportunities.
- `docs/pitch_outline.md`: Slide-by-slide deck outline and demo video checklist (strictly under 10 MB).

---

## Verification Plan

### Automated Checks

- Run `python src/build_master_dataset.py` and confirm zero errors.
- Verify no duplicate country rows in `dim_country.csv` or `fact_edu_latest.csv`, and no duplicate `(iso3, year)` rows in `fact_edu_yearly.csv`.
- Verify all 4 official CSVs are joined cleanly without broken country codes.

### Manual Checks

- Load the processed CSVs into Power BI Desktop and confirm relationships filter cleanly without double-counting.
- Check that every chart has clear titles, data-source notes, and matching numbers against the analysis notebook.
- Confirm the final demo video file size is under 10 MB.
