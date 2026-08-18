# Clinical Data Quality & Query Management Engine

A **Clinical Data Management (CDM)** project that mirrors what an **Application Support Engineer** does on a clinical data system: **detect issues in data**, **diagnose them**, **track them to resolution**, and **report anomalies** — the "software detective" loop described in the role.

## Why this project maps to the role

| Application Support responsibility | What this project does |
|---|---|
| **Monitor system performance & report anomalies** | Runs automated **edit checks** (validation rules) that flag anomalies across range, logic, completeness, and duplicates |
| **Identify & solve issues ("software detective")** | Auto-generates a **query (discrepancy)** for every failed check, with severity and a root-cause message |
| **Document issues & resolutions → knowledge base** | The **Open → Answered → Closed** lifecycle captures every resolution, with notes; code + this README act as runnable documentation |
| **Data handling & management (clinical context)** | Follows the real CDM flow: eCRF data → edit checks → query management → **data clean rate** before database lock |
| **Problem-solving & collaboration** | Rules are the tunable business-logic layer; the dashboard is the cross-functional reporting view |

## Pipeline