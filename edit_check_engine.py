#!/usr/bin/env python3
"""
Clinical Data Edit-Check & Query Engine (learning demo)
--------------------------------------------------------
Simulates the core daily task of a Clinical Data Management
support engineer: run automated edit checks on eCRF data and
raise a "query" (discrepancy) for every check that fails.

Run:    python3 edit_check_engine.py
Input:  clinical_data_demo.csv
Output: query_log.csv  (+ summary printed to the console)
"""
import csv
from datetime import datetime
from collections import Counter

INPUT_FILE = "clinical_data_demo.csv"
OUTPUT_FILE = "query_log.csv"


def parse_date(s):
    """Return a date object, or None if the value is blank/unparseable."""
    s = (s or "").strip()
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%d").date()


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def q(row, field, value, rule, expected, severity, message):
    """Build one query record."""
    return {
        "query_id": None,           # filled later
        "query_date": None,         # filled later
        "subject_id": row["subject_id"],
        "site": row["site"],
        "visit_name": row["visit_name"],
        "field": field,
        "value": value,
        "rule": rule,
        "expected": expected,
        "severity": severity,
        "status": "Open",
        "message": message,
    }


# ---------- SUBJECT-LEVEL CHECKS (run once per subject) ----------
def subject_checks(row):
    """Checks on fields that must be identical across a subject's visits."""
    queries = []

    # SEX_VALID: must be Male or Female (also catches blanks)
    sex = (row.get("sex") or "").strip()
    if sex not in ("Male", "Female"):
        queries.append(q(row, "sex", sex or "(blank)", "SEX_VALID",
                         "Male or Female", "High",
                         "Sex is missing or not a valid value"))

    # CONSENT_LOGIC: informed consent must be on/before enrollment
    consent = parse_date(row["informed_consent_date"])
    enrollment = parse_date(row["enrollment_date"])
    if consent and enrollment and consent > enrollment:
        queries.append(q(row, "informed_consent_date", str(consent),
                         "CONSENT_LOGIC", f"<= enrollment ({enrollment})",
                         "Medium", "Informed consent date is after enrollment date"))

    # AGE_MATCH: the age field should match the recorded birth date
    birth = parse_date(row["birth_date"])
    if birth and row.get("age", "").strip().isdigit():
        age = int(row["age"])
        approx = enrollment.year - birth.year if enrollment else None
        if approx is not None and abs(age - approx) > 3:
            queries.append(q(row, "age", str(age), "AGE_MATCH",
                             f"~{approx} from birth_date", "Medium",
                             "Age does not match the recorded birth date"))
    return queries


# ---------- RECORD-LEVEL CHECKS (run on every row) ----------
def record_checks(row):
    """Checks run on every subject-visit record."""
    queries = []

    # REQUIRED_FIELD: core visit-level fields must not be blank
    for f in ("visit_name", "visit_date", "age", "height_cm",
              "temperature_c", "systolic_bp", "diastolic_bp"):
        if not (row.get(f) or "").strip():
            queries.append(q(row, f, "(blank)", "REQUIRED_FIELD",
                             "non-empty", "High", f"Required field '{f}' is missing"))

    # AGE_RANGE: 18 - 90
    if row.get("age", "").strip().isdigit():
        age = int(row["age"])
        if not (18 <= age <= 90):
            queries.append(q(row, "age", str(age), "AGE_RANGE",
                             "18-90", "High", f"Age {age} outside allowed range 18-90"))

    # BP_RANGE: systolic 90-200, diastolic 40-130
    for f, lo, hi in (("systolic_bp", 90, 200), ("diastolic_bp", 40, 130)):
        v = (row.get(f) or "").strip()
        if v:
            try:
                n = float(v)
                if not (lo <= n <= hi):
                    queries.append(q(row, f, v, "BP_RANGE", f"{lo}-{hi}",
                                     "High", f"{f} {n} outside range {lo}-{hi}"))
            except ValueError:
                queries.append(q(row, f, v, "BP_FORMAT", "number",
                                 "Medium", f"{f} is not a number"))

    # TEMPERATURE_RANGE: 35.5 - 38.0 C
    v = (row.get("temperature_c") or "").strip()
    if v:
        try:
            t = float(v)
            if not (35.5 <= t <= 38.0):
                queries.append(q(row, "temperature_c", v, "TEMPERATURE_RANGE",
                                 "35.5-38.0", "Medium",
                                 f"Temperature {t} outside 35.5-38.0 C"))
        except ValueError:
            pass

    # WEIGHT: required + range 30 - 200
    v = (row.get("weight_kg") or "").strip()
    if not v:
        queries.append(q(row, "weight_kg", "(blank)", "WEIGHT_REQUIRED",
                         "30-200", "Medium", "Weight is required"))
    else:
        try:
            w = float(v)
            if not (30 <= w <= 200):
                queries.append(q(row, "weight_kg", v, "WEIGHT_RANGE",
                                 "30-200", "Medium", f"Weight {w} outside 30-200"))
        except ValueError:
            queries.append(q(row, "weight_kg", v, "WEIGHT_FORMAT",
                             "number", "Medium", "Weight must be a number"))

    # VISIT_DATE_LOGIC: visit date must be on/after enrollment
    enrollment = parse_date(row["enrollment_date"])
    visit = parse_date(row["visit_date"])
    if enrollment and visit and visit < enrollment:
        queries.append(q(row, "visit_date", str(visit), "VISIT_DATE_LOGIC",
                         f">= enrollment ({enrollment})", "High",
                         "Visit date is before enrollment date"))

    return queries


def duplicate_check(row, seen):
    """The same subject + visit must appear only once."""
    key = (row["subject_id"], row["visit_name"])
    if key in seen:
        return q(row, "visit_name", row["visit_name"], "DUPLICATE",
                 "unique per subject", "High", "Duplicate subject-visit record")
    seen.add(key)
    return None


def main():
    rows = load_rows(INPUT_FILE)
    seen_subjects = set()
    seen_visits = set()
    queries = []

    for row in rows:
        subj = row["subject_id"]
        if subj not in seen_subjects:
            seen_subjects.add(subj)
            queries.extend(subject_checks(row))
        queries.extend(record_checks(row))
        d = duplicate_check(row, seen_visits)
        if d:
            queries.append(d)

    # Assign IDs and date
    today = datetime.today().strftime("%Y-%m-%d")
    for i, qu in enumerate(queries, 1):
        qu["query_id"] = f"Q{i:03d}"
        qu["query_date"] = today

    # Write the query log
    cols = ["query_id", "query_date", "subject_id", "site", "visit_name",
            "field", "value", "rule", "expected", "severity", "status", "message"]
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for qu in queries:
            w.writerow(qu)

    # Summary
    print(f"Records processed : {len(rows)}")
    print(f"Queries raised    : {len(queries)}")
    print("\nBy rule:")
    for rule, n in Counter(qu["rule"] for qu in queries).most_common():
        print(f"  {rule:<20} {n}")
    print("\nBy site:")
    for site, n in Counter(qu["site"] for qu in queries).most_common():
        print(f"  {site:<12} {n}")
    print("\nBy severity:")
    for sev, n in Counter(qu["severity"] for qu in queries).most_common():
        print(f"  {sev:<10} {n}")
    print(f"\nWrote {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
