# Data dictionary

One row represents one aggregate observation from one published source table.

| Field | Definition |
|---|---|
| period_start / period_end | Inclusive dates represented by the observation |
| period_type | Month, quarter, financial year, calendar year, cumulative, etc. |
| citizenship | Country/citizenship label exactly as source defines it |
| application_location | Offshore, onshore, or unknown; preserve source definition |
| visa_subclass | Subclass or source grouping; do not infer |
| education_sector | Higher education, VET, ELICOS, school, etc., only where published |
| measure | Controlled measure name |
| value | Numeric count or rate |
| unit | persons, applications, decisions, percent, etc. |
| source_id | Stable identifier from config/sources.yml |
| source_table | Exact published table/sheet identifier |
| source_file | Downloaded source filename |
| retrieved_at | UTC timestamp of retrieval |

## Measure semantics

- `applications_lodged`: applications lodged in period; may not be decided in that period.
- `decisions`: applications finalised/decided in period.
- `grants`: grants among decisions in the same slice.
- `refusals`: refusals among decisions in the same slice.
- `grant_rate`: grants / decisions * 100, only if numerator and denominator align.
- `refusal_rate`: refusals / decisions * 100, only if numerator and denominator align.

Never derive refusal rate as refusals divided by applications lodged unless a source explicitly defines that metric and its cohort.
