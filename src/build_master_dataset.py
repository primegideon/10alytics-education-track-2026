"""
build_master_dataset.py
=======================
Merges the official Education Track datasets (Our World in Data / UNESCO)
with World Bank context tables (region labels and education spending) to
produce two clean, Power BI-ready CSV outputs:

    data/processed/dim_country.csv
        One row per country. Columns: iso3, country_name, region,
        income_group.  Used as the shared dimension in Power BI.

    data/processed/fact_edu_yearly.csv
        One row per (iso3, year). Contains all raw indicator values.
        Used for trend / time-series visuals.

    data/processed/fact_edu_latest.csv
        One row per country. Each indicator takes its most recent
        non-null value. Includes a companion *_year column for each
        metric so the reporting period is transparent on every chart.
        Used for maps, bar charts, and scatter plots.

Derived columns added to both fact tables:
    out_of_school_total          male + female out-of-school headcount
    secondary_gender_gap_pp      male minus female secondary net
                                 enrolment rate (percentage points)
    primary_to_secondary_drop_pp primary minus secondary net enrolment
                                 rate (percentage points); positive
                                 values indicate a retention cliff
    est_spend_per_sec_student_usd estimated annual USD spent per
                                 secondary student, calculated as
                                 (edu_spend_per_sec_student_pct_gdppc
                                  / 100) * gdp_per_capita_usd

Data sources
------------
Official (Our World in Data / UNESCO):
    data/official/out_of_school_children.csv
    data/official/gender_edu_gap.csv
    data/official/learning_adjusted_years.csv
    data/official/basic_edu_share.csv

World Bank context:
    data/raw/countries_metadata.csv
    data/raw/edu_expenditure_pct_gdp.csv
    data/raw/edu_spend_per_secondary_student_pct_gdppc.csv
    data/raw/gdp_per_capita_usd.csv

Usage
-----
    python src/build_master_dataset.py

Outputs are written to data/processed/. The script is idempotent;
re-running it overwrites existing output files.
"""

import os
import csv
import math

# ---------------------------------------------------------------------------
# Path configuration
# ---------------------------------------------------------------------------

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OFFICIAL = os.path.join(ROOT, "data", "official")
RAW = os.path.join(ROOT, "data", "raw")
PROCESSED = os.path.join(ROOT, "data", "processed")
os.makedirs(PROCESSED, exist_ok=True)


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def read_csv(path, encoding="utf-8-sig"):
    """Read a CSV file and return a list of dicts."""
    with open(path, encoding=encoding) as fh:
        return list(csv.DictReader(fh))


def to_float(value):
    """Convert a string to float; return None if blank or non-numeric."""
    if value is None:
        return None
    value = value.strip()
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def write_csv(path, fieldnames, rows):
    """Write a list of dicts to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"  Wrote {len(rows):,} rows -> {os.path.relpath(path, ROOT)}")


# ---------------------------------------------------------------------------
# Step 1: Load and clean dimension table (countries)
# ---------------------------------------------------------------------------

def load_dim_country():
    """
    Load World Bank country metadata.
    Strip trailing whitespace from region strings (artifact of the
    World Bank API response encoding).
    Returns a dict keyed by iso3.
    """
    rows = read_csv(os.path.join(RAW, "countries_metadata.csv"))
    country_map = {}
    for row in rows:
        iso3 = row["iso3"].strip()
        country_map[iso3] = {
            "iso3": iso3,
            "country_name": row["country_name"].strip(),
            "region": row["region"].strip(),
            "income_group": row["income_group"].strip(),
        }
    return country_map


# ---------------------------------------------------------------------------
# Step 2: Load official Education Track datasets
# ---------------------------------------------------------------------------

def load_out_of_school():
    """
    out_of_school_children.csv
    Returns dict: (iso3, year) -> {male, female}
    """
    rows = read_csv(os.path.join(OFFICIAL, "out_of_school_children.csv"))
    male_col = "Out-of-school children, adolescents and youth of primary and secondary school age, male (number)"
    female_col = "Out-of-school children, adolescents and youth of primary and secondary school age, female (number)"
    result = {}
    for row in rows:
        code = row["Code"].strip()
        year = row["Year"].strip()
        if not code or not year:
            continue
        result[(code, year)] = {
            "out_of_school_male": to_float(row[male_col]),
            "out_of_school_female": to_float(row[female_col]),
        }
    return result


def load_gender_edu_gap():
    """
    gender_edu_gap.csv
    Returns dict: (iso3, year) -> enrolment rates by level and sex.
    Column mapping uses exact header strings from the source file.
    """
    rows = read_csv(os.path.join(OFFICIAL, "gender_edu_gap.csv"))
    col_map = {
        "enrol_tertiary_female": "Combined gross enrolment ratio for tertiary education, female",
        "enrol_tertiary_male":   "Combined gross enrolment ratio for tertiary education, male",
        "enrol_secondary_male":  "Combined total net enrolment rate, secondary, male",
        "enrol_secondary_female":"Combined total net enrolment rate, secondary, female",
        "enrol_primary_female":  "Combined total net enrolment rate, primary, female",
        "enrol_primary_male":    "Combined total net enrolment rate, primary, male",
    }
    result = {}
    for row in rows:
        code = row["Code"].strip()
        year = row["Year"].strip()
        if not code or not year:
            continue
        result[(code, year)] = {k: to_float(row[v]) for k, v in col_map.items()}
    return result


def load_lays():
    """
    learning_adjusted_years.csv
    Returns dict: (iso3, year) -> lays value.
    """
    rows = read_csv(os.path.join(OFFICIAL, "learning_adjusted_years.csv"))
    col = "Learning-Adjusted Years of School"
    result = {}
    for row in rows:
        code = row["Code"].strip()
        year = row["Year"].strip()
        if not code or not year:
            continue
        result[(code, year)] = {"lays": to_float(row[col])}
    return result


def load_basic_edu_share():
    """
    basic_edu_share.csv
    Returns dict: (iso3, year) -> {no_formal_edu_pct, some_formal_edu_pct}
    """
    rows = read_csv(os.path.join(OFFICIAL, "basic_edu_share.csv"))
    no_col  = "Share of population with no formal education, 1820-2020"
    yes_col = "Share of population with some formal education, 1820-2020"
    result = {}
    for row in rows:
        code = row["Code"].strip()
        year = row["Year"].strip()
        if not code or not year:
            continue
        result[(code, year)] = {
            "no_formal_edu_pct":   to_float(row[no_col]),
            "some_formal_edu_pct": to_float(row[yes_col]),
        }
    return result


# ---------------------------------------------------------------------------
# Step 3: Load World Bank context datasets
# ---------------------------------------------------------------------------

def load_wb_indicator(filename, value_col_name):
    """
    Generic loader for the long-format World Bank CSVs.
    Returns dict: (iso3, year) -> float or None.
    """
    rows = read_csv(os.path.join(RAW, filename))
    result = {}
    for row in rows:
        iso3 = row["iso3"].strip()
        year = str(row["year"]).strip()
        result[(iso3, year)] = to_float(row["value"])
    return result


def load_wb_context():
    """
    Load all three World Bank spending / macro indicators.
    Returns a dict: (iso3, year) -> {edu_exp_pct_gdp, spend_per_sec_pct_gdppc, gdp_per_capita_usd}
    """
    edu_exp   = load_wb_indicator("edu_expenditure_pct_gdp.csv", "value")
    spend_sec = load_wb_indicator("edu_spend_per_secondary_student_pct_gdppc.csv", "value")
    gdp_pc    = load_wb_indicator("gdp_per_capita_usd.csv", "value")

    all_keys = set(edu_exp) | set(spend_sec) | set(gdp_pc)
    result = {}
    for key in all_keys:
        result[key] = {
            "edu_exp_pct_gdp":          edu_exp.get(key),
            "spend_per_sec_pct_gdppc":  spend_sec.get(key),
            "gdp_per_capita_usd":       gdp_pc.get(key),
        }
    return result


# ---------------------------------------------------------------------------
# Step 4: Derive computed columns
# ---------------------------------------------------------------------------

def compute_derived(row):
    """
    Add derived columns to a merged row dict.
    All inputs are floats or None; outputs follow the same convention.
    """
    male   = row.get("out_of_school_male")
    female = row.get("out_of_school_female")
    row["out_of_school_total"] = (
        male + female if (male is not None and female is not None) else None
    )

    sec_m = row.get("enrol_secondary_male")
    sec_f = row.get("enrol_secondary_female")
    row["secondary_gender_gap_pp"] = (
        sec_m - sec_f if (sec_m is not None and sec_f is not None) else None
    )

    # Average primary enrolment across sexes
    pri_m = row.get("enrol_primary_male")
    pri_f = row.get("enrol_primary_female")
    if pri_m is not None and pri_f is not None:
        avg_primary = (pri_m + pri_f) / 2.0
    elif pri_m is not None:
        avg_primary = pri_m
    elif pri_f is not None:
        avg_primary = pri_f
    else:
        avg_primary = None

    # Average secondary enrolment across sexes
    if sec_m is not None and sec_f is not None:
        avg_secondary = (sec_m + sec_f) / 2.0
    elif sec_m is not None:
        avg_secondary = sec_m
    elif sec_f is not None:
        avg_secondary = sec_f
    else:
        avg_secondary = None

    row["primary_to_secondary_drop_pp"] = (
        avg_primary - avg_secondary
        if (avg_primary is not None and avg_secondary is not None)
        else None
    )

    spend_pct = row.get("spend_per_sec_pct_gdppc")
    gdp_pc    = row.get("gdp_per_capita_usd")
    row["est_spend_per_sec_student_usd"] = (
        (spend_pct / 100.0) * gdp_pc
        if (spend_pct is not None and gdp_pc is not None)
        else None
    )

    return row


# ---------------------------------------------------------------------------
# Step 5: Build the yearly panel fact table
# ---------------------------------------------------------------------------

def build_yearly_panel(country_map, oos, gender, lays, basic, wb):
    """
    Merge all source dicts into one flat row per (iso3, year).
    Only includes rows where iso3 is a known country (excludes
    aggregates such as OWID_WRL and regional totals).
    """
    # Collect every (iso3, year) combination across all official sources
    all_keys = (set(oos) | set(gender) | set(lays) | set(basic)) & {
        (k[0], k[1]) for k in oos
        if k[0] in country_map
    }
    # Also include keys from wb context for known countries
    all_keys |= {k for k in wb if k[0] in country_map}
    # Re-filter to known countries only
    all_keys = {(iso3, year) for iso3, year in all_keys if iso3 in country_map}

    rows = []
    for iso3, year in sorted(all_keys):
        dim = country_map[iso3]
        row = {
            "iso3":         iso3,
            "country_name": dim["country_name"],
            "region":       dim["region"],
            "income_group": dim["income_group"],
            "year":         int(year),
        }
        row.update(oos.get((iso3, year), {
            "out_of_school_male": None, "out_of_school_female": None
        }))
        row.update(gender.get((iso3, year), {
            "enrol_tertiary_female": None, "enrol_tertiary_male": None,
            "enrol_secondary_male":  None, "enrol_secondary_female": None,
            "enrol_primary_female":  None, "enrol_primary_male": None,
        }))
        row.update(lays.get((iso3, year), {"lays": None}))
        row.update(basic.get((iso3, year), {
            "no_formal_edu_pct": None, "some_formal_edu_pct": None
        }))
        row.update(wb.get((iso3, year), {
            "edu_exp_pct_gdp": None,
            "spend_per_sec_pct_gdppc": None,
            "gdp_per_capita_usd": None,
        }))
        compute_derived(row)
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Step 6: Build the latest-available snapshot fact table
# ---------------------------------------------------------------------------

def build_latest_snapshot(yearly_rows):
    """
    Reduce the yearly panel to one row per country, taking the most
    recent non-null value for each metric independently.
    Adds a companion <metric>_year column for full transparency.
    """
    metric_cols = [
        "out_of_school_male", "out_of_school_female", "out_of_school_total",
        "enrol_tertiary_female", "enrol_tertiary_male",
        "enrol_secondary_male", "enrol_secondary_female",
        "enrol_primary_female", "enrol_primary_male",
        "secondary_gender_gap_pp", "primary_to_secondary_drop_pp",
        "lays",
        "no_formal_edu_pct", "some_formal_edu_pct",
        "edu_exp_pct_gdp", "spend_per_sec_pct_gdppc", "gdp_per_capita_usd",
        "est_spend_per_sec_student_usd",
    ]

    # Group by iso3
    by_country = {}
    for row in yearly_rows:
        iso3 = row["iso3"]
        by_country.setdefault(iso3, []).append(row)

    snapshot_rows = []
    for iso3, country_rows in sorted(by_country.items()):
        country_rows_sorted = sorted(country_rows, key=lambda r: r["year"])
        first = country_rows_sorted[0]
        snap = {
            "iso3":         iso3,
            "country_name": first["country_name"],
            "region":       first["region"],
            "income_group": first["income_group"],
        }
        for col in metric_cols:
            latest_val  = None
            latest_year = None
            for row in country_rows_sorted:
                val = row.get(col)
                if val is not None and not (isinstance(val, float) and math.isnan(val)):
                    latest_val  = val
                    latest_year = row["year"]
            snap[col]              = latest_val
            snap[f"{col}_year"]    = latest_year
        snapshot_rows.append(snap)
    return snapshot_rows


# ---------------------------------------------------------------------------
# Step 7: Build and write the dimension table
# ---------------------------------------------------------------------------

def build_dim_country(country_map):
    rows = [
        {
            "iso3":         v["iso3"],
            "country_name": v["country_name"],
            "region":       v["region"],
            "income_group": v["income_group"],
        }
        for v in sorted(country_map.values(), key=lambda x: x["iso3"])
    ]
    return rows


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

YEARLY_COLS = [
    "iso3", "country_name", "region", "income_group", "year",
    "out_of_school_male", "out_of_school_female", "out_of_school_total",
    "enrol_tertiary_female", "enrol_tertiary_male",
    "enrol_secondary_male", "enrol_secondary_female",
    "enrol_primary_female", "enrol_primary_male",
    "secondary_gender_gap_pp", "primary_to_secondary_drop_pp",
    "lays",
    "no_formal_edu_pct", "some_formal_edu_pct",
    "edu_exp_pct_gdp", "spend_per_sec_pct_gdppc", "gdp_per_capita_usd",
    "est_spend_per_sec_student_usd",
]

DIM_COLS = ["iso3", "country_name", "region", "income_group"]


def main():
    print("=== build_master_dataset.py ===")
    print()

    print("[1/7] Loading country dimension ...")
    country_map = load_dim_country()
    print(f"      {len(country_map)} countries loaded.")

    print("[2/7] Loading out-of-school children data ...")
    oos = load_out_of_school()

    print("[3/7] Loading gender enrolment gap data ...")
    gender = load_gender_edu_gap()

    print("[4/7] Loading Learning-Adjusted Years of School (LAYS) ...")
    lays = load_lays()

    print("[5/7] Loading basic education share data ...")
    basic = load_basic_edu_share()

    print("[6/7] Loading World Bank context (spending, GDP) ...")
    wb = load_wb_context()

    print("[7/7] Building and writing output tables ...")

    # Dimension table
    dim_rows = build_dim_country(country_map)
    write_csv(
        os.path.join(PROCESSED, "dim_country.csv"),
        DIM_COLS,
        dim_rows,
    )

    # Yearly panel
    yearly_rows = build_yearly_panel(country_map, oos, gender, lays, basic, wb)
    write_csv(
        os.path.join(PROCESSED, "fact_edu_yearly.csv"),
        YEARLY_COLS,
        yearly_rows,
    )

    # Latest-available snapshot
    snapshot_rows = build_latest_snapshot(yearly_rows)
    snapshot_cols = (
        DIM_COLS
        + [c for c in YEARLY_COLS if c not in DIM_COLS + ["year"]]
        + [f"{c}_year" for c in YEARLY_COLS if c not in DIM_COLS + ["year"]]
    )
    write_csv(
        os.path.join(PROCESSED, "fact_edu_latest.csv"),
        snapshot_cols,
        snapshot_rows,
    )

    print()
    print("Build complete.")


if __name__ == "__main__":
    main()
