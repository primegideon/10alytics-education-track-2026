# Pitch Deck Outline and Demo Video Script
# 10Alytics Global Hackathon 2026 — Track 3: Education

---

## Slide Structure (10-Minute Presentation + Demo)

---

### Slide 1: Title Slide

**Title:** EduWaste and Retention Diagnostic
**Subtitle:** Quantifying the Cost of School Dropout and Learning Gaps Under SDG 12
**Team name and hackathon branding**

---

### Slide 2: The Problem (Problem Relevance — 20% of judging score)

**Headline:** Hundreds of millions of children are out of school. The resources
procured for them are not.

- Global out-of-school total: 178.2 million children and youth (latest available year per country)
- Concentration in Sub-Saharan Africa (61.2M) and South Asia (72.7M): 133.9 million (75.1% of global total)
- SDG 12 framing: wasted textbooks, hardware, infrastructure, and budget
  are a consumption and production problem, not just an access problem

**Visual:** Regional bar chart (fig_oos_by_region.png)

---

### Slide 3: The Data and Method (Technical Implementation — 20%)

**Headline:** Four official UNESCO datasets, enriched with World Bank
region and spending data, merged into a single star-schema model.

- Data sources: Our World in Data / UNESCO + World Bank Open Data
- Pipeline: Python (build_master_dataset.py)
- Output: dim_country + fact_edu_yearly + fact_edu_latest
- Dashboard: Power BI (three pages)
- Key derived metrics: out_of_school_total, primary_to_secondary_drop_pp,
  secondary_gender_gap_pp, est_spend_per_sec_student_usd

---

### Slide 4: Finding 1 — The Retention Cliff (Impact — 20%)

**Headline:** In low-income countries, a median 43.3 out of every 100 primary
completers do not proceed to secondary school — reaching 72.2 pp in Mozambique
(2015, internally consistent data).

- Boxplot by income group (fig_retention_cliff_income.png)
- Lead example: Mozambique 72.2 pp (both enrolment inputs from 2015; internally consistent)
- Supporting examples: Malawi 69.3 pp, Burundi 65.3 pp, Angola 64.5 pp — all with
  contemporaneous data years
- Kiribati (74.1 pp) and Zambia (70.4 pp) are included in the full table with a
  [CAUTION] data quality flag; their inputs span non-contemporaneous years and are
  not cited as headline figures
- SDG 12 implication: one full set of secondary-level resources wasted
  per non-progressing student

---

### Slide 5: Finding 2 — Spending vs. Learning (Innovation — 20%)

**Headline:** High spending does not guarantee high learning outcomes.
Countries in the high-spend / low-LAYS quadrant are the highest-priority
targets for resource efficiency reform.

- Scatter chart: LAYS vs. education expenditure (fig_lays_vs_spending.png)
- Pearson r = 0.121 (latest-available cross-section, n = 167 countries)
- 34 countries in the high-spend / low-LAYS quadrant (e.g. Rwanda, Mauritania, Mozambique, Botswana, South Africa)

---

### Slide 6: Finding 3 — Gender Gap (Impact and Scalability — 20%)

**Headline:** Secondary enrollment gender gaps reach up to 26.2 percentage points
in Afghanistan (2018 data) — with Lesotho showing the sharpest female-favoring
gap at -17.3 pp — structurally limiting SDG 12 literacy reach.

- Horizontal bar chart (fig_gender_gap_top20.png)
- Libya (58.45 pp) is included in the chart for completeness; the underlying
  enrolment data is sourced from 1980 and is not representative of current
  conditions. The chart should carry the annotation: "Libya: UNESCO data from
  1980 — not suitable for policy comparison."
- Lead figures for verbal citation: Afghanistan 26.2 pp (2018), Chad 13.0 pp
  (2018), Guinea 13.0 pp (2018)
- Note on long-term SDG 12 compounding effect of gender-based non-attendance

---

### Slide 7: Recommendations (Presentation and Pitch — 10%)

Three board-ready recommendations with the data number behind each:

1. **Reusable materials first:** Redirect procurement in top-quartile
   retention-cliff countries from single-use consumables to reusable
   or digital learning materials.
2. **Spending audit in high-spend / low-LAYS systems:** Commission
   resource-efficiency reviews in countries identified in the
   LAYS-vs-spending quadrant analysis.
3. **Gender parity as an SDG 12 prerequisite:** Conditional resource
   allocation tied to gender enrollment parity targets in the
   highest-gap countries.

---

### Slide 8: Dashboard Demo (live or recorded)

Transition to the Power BI dashboard walkthrough.

**Talking points per page:**
- Page 1 (Global and Regional Overview): Filter to Sub-Saharan Africa.
  Show out-of-school headcount and LAYS side by side.
- Page 2 (Gender and Retention Gaps): Filter to low-income countries.
  Show primary-to-secondary drop-off and gender gap.
- Page 3 (Spending and SDG 12 Efficiency): Show the scatter visual.
  Click a high-spend / low-LAYS country to show its profile.

---

### Slide 9: Limitations and Caveats

- Indicators have different latest reporting years per country.
- est_spend_per_sec_student_usd is an approximation.
- Correlation does not imply causation; confounders are not controlled.
- Synthetic-free: all data sourced from open, public databases.

---

### Slide 10: Closing

**Headline:** The data is clear. The resources are being spent.
The question is whether they reach the students they are meant for.

Team name, GitHub repository link, and data source credits.

---

## Demo Video Checklist

- [ ] Record at 1280 x 720 (720p) using OBS Studio or Loom
- [ ] Duration: 2 minutes 30 seconds to 3 minutes maximum
- [ ] Show: pipeline script output, all three Power BI dashboard pages,
       and at least one slicer/filter interaction
- [ ] Export as .mp4
- [ ] Compress with ffmpeg if file size exceeds 10 MB:
      ffmpeg -i demo_raw.mp4 -vcodec libx264 -crf 28 -acodec aac demo_final.mp4
- [ ] Verify: final file is strictly under 10 MB before portal upload
