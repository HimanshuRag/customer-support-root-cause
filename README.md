# Customer Support Root-Cause Analysis

A Business Analyst portfolio case study using Python and SQLite. Which issue categories should a support team investigate first to reduce repeat contacts and escalations?

## Run locally

Run `python run.py` with Python 3.10 or later. No packages or credentials are required. Python generates fictional tickets with a fixed seed and loads SQLite. The SQL uses window functions, joins and conditional aggregation to calculate case-level metrics.

- [Findings and proposed pilot](reports/findings.md)
- [Issue-category KPI export](reports/reason_metrics.csv)
- [Database schema and analytical queries](analysis.sql)

## Scope and metrics

The simulated ticket log covers April 2026. One ticket represents one contact, and a case groups contacts about the same issue. Cases opened April 1–23 have a complete seven-day follow-up window. The first ticket determines the issue category.

| Metric | Definition |
| --- | --- |
| Repeat-contact rate | Cases with a follow-up within 168 hours divided by eligible cases |
| First-contact resolution | Cases resolved at first contact with no first-contact escalation and no follow-up within 168 hours, divided by eligible cases |
| Escalation rate | Cases escalated at first contact or within the seven-day window divided by eligible cases |
| Repeat volume rank | Dense rank by cases with at least one follow-up |

The synthetic data demonstrates the analysis. Establishing an operational root cause requires evidence from transcripts and the real workflow.
