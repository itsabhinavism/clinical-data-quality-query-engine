# Clinical Data Quality & Query Management Engine

A Clinical Data Management (CDM) project that mirrors what an Application
Support Engineer does on a clinical data system: detect issues in data,
diagnose them, track them to resolution, and report anomalies - the
"software detective" loop described in the role.

---

## Table of Contents
- Why this project
- Features
- Pipeline
- Project Structure
- Edit Checks Implemented
- Dashboard - Clinical Dashboard
- Getting Started
- Expected Output
- How to Extend
- Tech Stack
- Honest Note
- License

---

## Why this project

This project mirrors the day-to-day work of an Application Support Engineer
in a clinical data environment. It takes raw eCRF data, runs automated
validation (edit checks), flags issues as queries (discrepancies), tracks
them to resolution, and reports a data clean rate - end to end.

| Application Support responsibility | What this project does |
|---| ---|
| Monitor system performance and report anomalies | Runs automated edit checks that flag anomalies across range, logic, completeness, and duplicates |
| Identify and solve issues (\u201csoftware detective\u201d) | Auto-generates a query (discrepancy) for every failed check, with severity and a root-cause message |
| Document issues and resolutions, build knowledge base | The Open / Answered / Closed lifecycle captures every resolution with notes; code plus this README act as runnable documentation |
| Data handling and management (clinical context) | Follows the real CDM flow: eCRF data, edit checks, query management, data clean rate before database lock |
| Problem-solving and collaboration | Rules are the tunable business-logic layer; the dashboard is the cross-functional reporting view |

---

## Features

- 8 rule types of automated edit checks (range, completeness, date logic, duplicate, cross-field, subject-level logic)
- Subject-level and record-level checks (once per subject vs. every row)
- Query log generation with severity, expected value, and a root-cause message
- Query resolution lifecycle: Open / Answered / Closed with notes
- Data clean rate (the headline metric before database lock)
- CSV input/output - runs with zero dependencies

---

## Pipeline

    clinical_data_demo.csv  ->  edit_check_engine.py  ->  query_log.csv  ->  Clinical Dashboard
        (raw eCRF data)         (edit checks -> queries)   (discrepancy log)     (track + report)

---

## Project Structure

    clinical-data-quality-query-engine/
    |-- README.md                     <- this file
    |-- edit_check_engine.py          <- Python edit-check and query engine
    |-- clinical_data_demo.csv        <- raw demo eCRF data (25 records, 3 sites)
    |-- query_log.csv                 <- generated query/discrepancy log
    +-- dashboard/
        |-- Clinical Dashboard.xlsx   <- Excel/Sheets reporting dashboard
        +-- README.md                 <- dashboard docs

---

## Edit Checks Implemented

| Rule | What it catches | Severity |
|---| ---|
| AGE_RANGE / AGE_MATCH | Age out of 18-90, or inconsistent with birth date | High / Medium |
| SEX_VALID | Missing or invalid sex | High |
| BP_RANGE | Blood pressure outside limits | High |
| TEMPERATURE_RANGE | Temperature outside 35.5-38.0 C | Medium |
| VISIT_DATE_LOGIC | Visit date before enrollment | High |
| CONSENT_LOGIC | Consent after enrollment | Medium |
| DUPLICATE | Repeating subject + visit | High |
| WEIGHT_REQUIRED | Missing weight | Medium |

The demo dataset (clinical_data_demo.csv) contains 8 deliberately seeded
errors so every rule has something to catch.

---

## Dashboard - Clinical Dashboard

An Excel / Google Sheets dashboard that tracks query resolution by site,
rule, severity, and status, plus a live data clean rate.

- Raw Queries - untouched source (query log)
- Cleaned Queries - working copy with a Status dropdown (Open / Answered / Closed) plus notes
- KPIs - totals, severity split, and Data Clean Rate

On the demo data the clean rate is 77.8% = 1 - (2 open / 9 total).

---

## Getting Started

### Prerequisites
- Python 3 (standard library only, no pip installs needed)

### Run the engine

    cd clinical-data-quality-query-engine
    python3 edit_check_engine.py

This reads clinical_data_demo.csv, runs the edit checks, and writes query_log.csv.

### Open the dashboard
Open dashboard/Clinical Dashboard.xlsx (or rebuild it in Google Sheets by
importing query_log.csv and adding the KPI formulas).

---

## Expected Output

    Records processed : 25
    Queries raised    : 9

    By site:
      Site-01   4
      Site-02   3
      Site-03   2

    By severity:
      High      5
      Medium    4

    Wrote query_log.csv

---

## How to Extend

- Add a new check (for example: if AE reported = Yes, then AE details must be filled)
- Tune a threshold and re-run (for example, change the weight range) and see the output change
- Move the data to a SQL table and run the same logic in SQL
- Add query aging (days open) to the dashboard

---

## Tech Stack

- Python 3 (standard library: csv, datetime, collections)
- Excel / Google Sheets (COUNTIF, pivot tables, charts, conditional formatting)

---

## Honest Note

Built as a learning / portfolio project with synthetic demo data while
growing Python skills. The engine was scaffolded with the help of an AI
coding assistant (Hermes), then reviewed, understood, and modified by me -
I can explain every rule and how thresholds are tuned.

---

## License

MIT - free to use, study, and adapt. Synthetic data only - not for medical
or regulatory use.
