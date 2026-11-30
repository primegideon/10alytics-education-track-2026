"""
_validate.py
============
Post-build integrity checks for the three processed output tables.

Checks performed:
    dim_country       — no duplicate iso3 values; no blank region or income_group.
    fact_edu_yearly   — no duplicate (iso3, year) composite keys.
    fact_edu_latest   — no duplicate iso3 values.

On success, prints row counts and spot-checks three representative countries
(NGA, IND, GBR) for key derived metrics.

Usage
-----
    python src/_validate.py

Exit behaviour: prints FAIL lines for each violation found, or a summary on
success. Does not raise exceptions.
"""

import csv
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def read_csv(path):
    """Read a CSV file and return a list of dicts."""
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    errors = []

    # ------------------------------------------------------------------
    # dim_country
    # ------------------------------------------------------------------
    dim = read_csv(os.path.join(ROOT, "data", "processed", "dim_country.csv"))
    iso3s = [r["iso3"] for r in dim]
    duplicates = [x for x in set(iso3s) if iso3s.count(x) > 1]
    if duplicates:
        errors.append("dim_country duplicate iso3 values: " + str(duplicates))
    blank_dim = [r for r in dim if not r["region"] or not r["income_group"]]
    if blank_dim:
        errors.append(
            "dim_country blank region or income_group: "
            + str(len(blank_dim))
            + " rows"
        )

    # ------------------------------------------------------------------
    # fact_edu_yearly
    # ------------------------------------------------------------------
    yearly = read_csv(os.path.join(ROOT, "data", "processed", "fact_edu_yearly.csv"))
    keys = [(r["iso3"], r["year"]) for r in yearly]
    duplicate_keys = [x for x in set(keys) if keys.count(x) > 1]
    if duplicate_keys:
        errors.append(
            "fact_edu_yearly duplicate (iso3, year) keys: "
            + str(duplicate_keys[:5])
        )

    # ------------------------------------------------------------------
    # fact_edu_latest
    # ------------------------------------------------------------------
    latest = read_csv(os.path.join(ROOT, "data", "processed", "fact_edu_latest.csv"))
    latest_iso3s = [r["iso3"] for r in latest]
    latest_duplicates = [x for x in set(latest_iso3s) if latest_iso3s.count(x) > 1]
    if latest_duplicates:
        errors.append("fact_edu_latest duplicate iso3 values: " + str(latest_duplicates))

    # ------------------------------------------------------------------
    # Report
    # ------------------------------------------------------------------
    if errors:
        for message in errors:
            print("FAIL: " + message)
        return

    print("All validation checks passed.")
    print("  dim_country:      " + str(len(dim)) + " rows")
    print("  fact_edu_yearly:  " + str(len(yearly)) + " rows")
    print("  fact_edu_latest:  " + str(len(latest)) + " rows")

    spot_check_countries = ["NGA", "IND", "GBR"]
    for iso3 in spot_check_countries:
        row = next((r for r in latest if r["iso3"] == iso3), None)
        if row:
            print(
                "  "
                + iso3
                + ": out_of_school_total=" + str(row["out_of_school_total"])
                + " | lays=" + str(row["lays"])
                + " | primary_to_secondary_drop_pp=" + str(row["primary_to_secondary_drop_pp"])
                + " | est_spend_per_sec_student_usd=" + str(row["est_spend_per_sec_student_usd"])
            )


if __name__ == "__main__":
    main()
