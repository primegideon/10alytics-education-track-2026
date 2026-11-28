# Impact Assessment
# 10Alytics Global Hackathon 2026 — Track 3: Education
# SDG 12 (Responsible Consumption and Production)

## Overview

This document records the data-backed SDG 12 impact numbers derived from
`data/processed/fact_edu_latest.csv` and `data/processed/fact_edu_yearly.csv`.
Every figure includes the method, filters, and data period behind it so the
analysis is fully reproducible and auditable by judges.

---

## Finding 1: Scale of the Out-of-School Problem

**Metric:** Total out-of-school children, adolescents and youth (primary and secondary age).

**Method:** Sum of `out_of_school_total` across all countries in `fact_edu_latest.csv`,
using the most recent available year per country. Countries with no reported value
are excluded from the sum.

**SDG 12 Link:** Every child who drops out before or during secondary school
represents wasted expenditure on school construction, textbooks, stationery,
and digital devices procured for that year of schooling. If the student does
not attend, the physical resources remain unused, expire, or are discarded.

**Result:** 178.2 million children globally are out of school as of the
latest available year per country. Of these, 133.9 million (75.1%) are in
Sub-Saharan Africa (61.2 M) and South Asia (72.7 M).

Mean estimated USD spend per secondary student in focus regions:
- South Asia: $340
- Sub-Saharan Africa: $435

---

## Finding 2: Primary-to-Secondary Retention Cliff

**Metric:** `primary_to_secondary_drop_pp` — the difference in percentage points
between average primary net enrolment and average secondary net enrolment.

**Method:** Computed per country in `build_master_dataset.py`. Analysed by
income group and region in Section 2 of the EDA notebook.

**SDG 12 Link:** A country with a retention cliff of, for example, 30 percentage
points loses roughly 30 out of every 100 primary completers before they enter
secondary school. Each lost student represents one full set of secondary-level
textbooks, uniforms, and infrastructure capacity procured for a student who
never arrived. Where paper-based, single-use consumables are the norm, this
waste is non-recoverable.

**Recommended action:** Prioritise countries in the top quartile of
`primary_to_secondary_drop_pp` within Sub-Saharan Africa and South Asia for
targeted retention programmes and transition to reusable or digital learning
materials.

**Result:**

Median primary-to-secondary drop-off by income group:
- Low income: 45.0 pp
- Lower middle income: 34.9 pp
- Upper middle income: 15.2 pp
- High income: 4.1 pp

Top 10 countries by retention cliff (percentage points):

| Country      | Region                      | Drop-off (pp) |
|--------------|-----------------------------|---------------|
| Mozambique   | Sub-Saharan Africa          | 72.2          |
| Malawi       | Sub-Saharan Africa          | 69.3          |
| Burundi      | Sub-Saharan Africa          | 65.3          |
| Angola       | Sub-Saharan Africa          | 64.5          |
| Sierra Leone | Sub-Saharan Africa          | 62.6          |
| Rwanda       | Sub-Saharan Africa          | 58.9          |
| Cambodia     | East Asia & Pacific         | 56.2          |
| Tanzania     | Sub-Saharan Africa          | 54.8          |
| Chad         | Sub-Saharan Africa          | 54.3          |
| Argentina    | Latin America & Caribbean   | 54.0          |

9 of the top 10 are in Sub-Saharan Africa. Each country with a cliff above
50 pp is losing more than half its primary cohort before secondary entry.

---

## Finding 3: Learning-Adjusted Years of Schooling vs. Education Spending

**Metric:** LAYS (`lays`) vs. education expenditure as a percentage of GDP
(`edu_exp_pct_gdp`) and estimated USD spend per secondary student
(`est_spend_per_sec_student_usd`).

**Method:** Cross-sectional scatter analysis in Section 4 of the EDA notebook.
Pearson correlation coefficient reported. Countries in the upper-left quadrant
(high spending, low LAYS) are classified as high-resource-waste systems.

**SDG 12 Link:** A country spending a large share of GDP on education but
producing low learning-adjusted years of schooling indicates that resources
are consumed without producing the intended outcome. This is structurally
equivalent to procurement waste: inputs are purchased but outputs are not
delivered.

**Result:**

Pearson correlation (LAYS vs. edu_exp_pct_gdp): r = 0.105 (very weak positive).
This near-zero correlation means that simply spending more of GDP on education
does not reliably produce higher learning-adjusted years of schooling.

35 countries fall in the high-spending / low-LAYS quadrant (expenditure above
the cross-section median of 4.25% GDP, LAYS below the median of 8.03 years).
The most extreme cases:

| Country         | Region                 | Spending (% GDP) | LAYS  |
|-----------------|------------------------|-------------------|-------|
| Rwanda          | Sub-Saharan Africa     | 4.6               | 3.9   |
| Mauritania      | Sub-Saharan Africa     | 7.6               | 4.2   |
| Mozambique      | Sub-Saharan Africa     | 6.0               | 4.5   |
| Eswatini        | Sub-Saharan Africa     | 6.0               | 4.5   |
| Burkina Faso    | Sub-Saharan Africa     | 5.3               | 4.5   |
| Solomon Islands | East Asia & Pacific    | 8.3               | 4.7   |
| Senegal         | Sub-Saharan Africa     | 6.2               | 4.8   |
| Botswana        | Sub-Saharan Africa     | 8.1               | 5.1   |
| South Africa    | Sub-Saharan Africa     | 6.0               | 5.6   |

These countries are consuming education resources at above-median rates but
delivering below-median learning outcomes, the clearest cases of SDG 12
resource inefficiency in the education sector.

---

## Finding 4: Gender Enrollment Gap

**Metric:** `secondary_gender_gap_pp` — male minus female secondary net enrolment
rate.

**Method:** Computed per country in `build_master_dataset.py`. Top 20 countries
by absolute gap analysed in Section 3 of the EDA notebook.

**SDG 12 Link:** Gender-driven non-attendance means that schools, materials,
and teachers are provisioned for a full cohort but serve only part of it.
In addition, girls who do not complete secondary school are less likely
to become sustainability-literate adults capable of adopting and advocating
responsible consumption behaviours, compounding the SDG 12 deficit over
the long term.

---

## Methodology Notes

- All values are sourced from public, open databases (Our World in Data / UNESCO
  and World Bank Open Data). No values are simulated or estimated beyond the
  derived columns documented in `README.md`.
- `fact_edu_latest.csv` uses the most recent non-null value per country per
  indicator. The source year for each value is recorded in the companion
  `_year` column.
- `est_spend_per_sec_student_usd` is an approximation and should be labelled
  as such in all visualisations and slides.
- Correlation findings do not imply causation. Country-level confounders
  (conflict, governance quality, demographic structure) are not controlled for.

---

## Recommended Actions for the Board (Executive Summary Framing)

1. Redirect a share of education procurement budgets in high-retention-cliff
   countries from single-use paper consumables to reusable or digital materials.
2. Prioritise sustainability literacy curriculum rollout in countries where LAYS
   is low relative to spending, as these systems are already consuming resources
   without producing full educational value.
3. Address gender enrollment gaps as a prerequisite for effective SDG 12 education:
   a less inclusive school system cannot be a resource-efficient one.
