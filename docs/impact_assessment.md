# SDG 12 Impact Assessment

**EduWaste and Retention Diagnostic**
10Alytics Global Hackathon 2026 — Track 3: Education

---

## Overview

This document presents the data-backed SDG 12 impact findings derived from
`data/processed/fact_edu_latest.csv` and `data/processed/fact_edu_yearly.csv`.
Every figure includes the method, filters, and data period to ensure full
reproducibility.

---

## Finding 1: Scale of Out-of-School Participation

**Metric:** Total out-of-school children, adolescents and youth (primary and secondary age).

**Method:** Sum of `out_of_school_total` across all countries in `fact_edu_latest.csv`,
using the most recent available year per country. Countries with no reported value
are excluded from the sum.

**SDG 12 link:** Every child who exits school before or during secondary level
represents wasted expenditure on school construction, textbooks, stationery,
and digital devices procured for that year of schooling. Where the student does
not attend, those physical resources remain unused, expire, or are discarded.

**Result:** 178.2 million children globally are out of school as of the latest
available year per country. Of these, 133.9 million (75.1%) are in Sub-Saharan
Africa (61.2 million) and South Asia (72.7 million).

Mean estimated spend per secondary student in focus regions:
- South Asia: USD 340
- Sub-Saharan Africa: USD 435

---

## Finding 2: Primary-to-Secondary Retention Cliff

**Metric:** `primary_to_secondary_drop_pp` — the difference in percentage points
between average primary net enrolment and average secondary net enrolment.

**Method:** Computed per country in `src/build_master_dataset.py`. Analysed by
income group and region in the EDA notebook.

**SDG 12 link:** A retention cliff of 30 percentage points means roughly 30 out of
every 100 primary completers do not enter secondary school. Each represents one full
set of secondary-level textbooks, uniforms, and infrastructure capacity procured for
a student who never arrived. Where paper-based, single-use consumables are the norm,
this waste is non-recoverable.

**Result:**

Median primary-to-secondary drop-off by income group:

| Income group | Median drop-off |
|---|---|
| Low income | 43.3 pp |
| Lower middle income | 36.1 pp |
| Upper middle income | 16.5 pp |
| High income | 4.6 pp |

Top countries by retention cliff:

| Country | Region | Drop-off (pp) | Data quality |
|---|---|---|---|
| Kiribati | East Asia & Pacific | 74.1 | Caution: primary 1989, secondary 2005 |
| Mozambique | Sub-Saharan Africa | 72.2 | Consistent: both inputs 2015 |
| Zambia | Sub-Saharan Africa | 70.4 | Caution: secondary data from 1980 |
| Malawi | Sub-Saharan Africa | 69.3 | Consistent: both inputs 2007–2018 |
| Burundi | Sub-Saharan Africa | 65.3 | Consistent: both inputs 2018 |
| Angola | Sub-Saharan Africa | 64.5 | Consistent: both inputs 2010–2011 |
| Sierra Leone | Sub-Saharan Africa | 62.6 | Consistent: both inputs 2015–2018 |
| Tunisia | Middle East & North Africa | 60.0 | Caution: secondary 1985, primary 2009 |
| Mexico | Latin America & Caribbean | 59.0 | Caution: secondary 2017, primary 1998 |
| Rwanda | Sub-Saharan Africa | 58.9 | Consistent: both inputs 2018 |

Preferred lead example for analysis: Mozambique (72.2 pp, 2015, internally consistent).
Kiribati and Zambia figures should be caveated where cited — their inputs span
non-contemporaneous years.

Six of the top ten are in Sub-Saharan Africa. Each country with a cliff above
50 pp is losing more than half its primary cohort before secondary entry.

---

## Finding 3: Learning-Adjusted Years of Schooling vs. Education Spending

**Metric:** LAYS (`lays`) vs. education expenditure as a percentage of GDP
(`edu_exp_pct_gdp`) and estimated USD spend per secondary student
(`est_spend_per_sec_student_usd`).

**Method:** Cross-sectional scatter analysis. Pearson correlation coefficient
reported. Countries in the upper-left quadrant (high spending, low LAYS) are
classified as high-resource-waste systems.

**SDG 12 link:** A country spending a large share of GDP on education but producing
low learning-adjusted years of schooling indicates that resources are consumed without
producing the intended outcome. This is structurally equivalent to procurement waste:
inputs are purchased but outputs are not delivered.

**Result:**

Pearson correlation (LAYS vs. `edu_exp_pct_gdp`): r = 0.121 (very weak positive).
Simply spending more of GDP on education does not reliably produce higher
learning-adjusted years of schooling.

34 countries fall in the high-spending / low-LAYS quadrant (expenditure above the
cross-section median of 4.25% GDP, LAYS below the median of 8.01 years):

| Country | Region | Spending (% GDP) | LAYS |
|---|---|---|---|
| Rwanda | Sub-Saharan Africa | 4.6 | 3.9 |
| Mauritania | Sub-Saharan Africa | 7.6 | 4.2 |
| Mozambique | Sub-Saharan Africa | 6.0 | 4.5 |
| Eswatini | Sub-Saharan Africa | 6.0 | 4.5 |
| Burkina Faso | Sub-Saharan Africa | 5.3 | 4.5 |
| Solomon Islands | East Asia & Pacific | 8.3 | 4.7 |
| Senegal | Sub-Saharan Africa | 6.2 | 4.8 |
| Botswana | Sub-Saharan Africa | 8.1 | 5.1 |
| South Africa | Sub-Saharan Africa | 6.0 | 5.6 |

These countries consume education resources at above-median rates while delivering
below-median learning outcomes — the clearest cases of SDG 12 resource inefficiency
in the education sector.

---

## Finding 4: Secondary Gender Enrollment Gap

**Metric:** `secondary_gender_gap_pp` — male minus female secondary net enrolment rate.

**Method:** Computed per country in `src/build_master_dataset.py`. Top 20 countries
by absolute gap analysed in the EDA notebook.

**SDG 12 link:** Gender-driven non-attendance means schools, materials, and teachers
are provisioned for a full cohort but serve only part of it. Girls who do not complete
secondary school are also less likely to become sustainability-literate adults capable
of adopting and advocating responsible consumption behaviours, compounding the SDG 12
deficit over the long term.

**Data quality note — Libya:** Libya appears at the top of the gender gap chart with
a 58.45 pp male-favouring gap. The underlying enrolment figures derive from 1980 — the
most recent year UNESCO holds for Libya in this series. This figure is 44 years old and
does not reflect Libya's current situation. Libya is excluded from policy recommendations.
The preferred headline figure from recent data is Afghanistan (26.19 pp, 2018).

---

## Methodology Notes

- All values are sourced from public, open databases (Our World in Data / UNESCO and
  World Bank Open Data). No values are simulated or estimated beyond the derived columns
  documented in `README.md`.
- `fact_edu_latest.csv` uses the most recent non-null value per country per indicator.
  The source year is recorded in the companion `_year` column.
- `est_spend_per_sec_student_usd` is an approximation computed from two separate
  indicators and is labelled as such in all visualisations. Both inputs are taken from
  the same year to avoid mixing different reporting periods.
- `primary_to_secondary_drop_pp` is an enrolment gap proxy, not a direct cohort
  transition rate. It measures the difference between average primary NER and average
  secondary NER for the same country at the most recent available year per indicator.
  Actual cohort transition rates require linked cohort or administrative data not
  available in this dataset.
- Primary and secondary enrolment rates use Net Enrolment Rate (NER). Tertiary uses
  Gross Enrolment Ratio (GER) because UNESCO does not publish a tertiary NER. Tertiary
  figures are not used in retention or gender gap calculations.
- Correlation findings do not imply causation. Country-level confounders including
  conflict, governance quality, and demographic structure are not controlled for.

---

## Recommended Actions

1. Redirect a share of education procurement budgets in high-retention-cliff countries
   from single-use paper consumables to reusable or digital learning materials.
2. Prioritise sustainability literacy curriculum rollout in countries where LAYS is low
   relative to spending — these systems are already consuming resources without producing
   full educational value.
3. Address gender enrollment gaps as a prerequisite for effective SDG 12 education: a
   less inclusive school system cannot be a resource-efficient one.
