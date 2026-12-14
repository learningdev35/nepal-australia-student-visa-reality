# Nepal–Australia Student Visa Reality Project 2026

An open, reproducible research project examining Australian student visa outcomes involving Nepali applicants, alongside consent-based first-person accounts from students such as Dipak.

**Research principles**
- Official sources first; preserve source files, publication dates, table identifiers and licences.
- Separate offshore/onshore, applications lodged, decisions, grants and refusals. Never mix denominators.
- A refusal is an administrative outcome, not proof of discrimination, fraud or agent misconduct.
- Never publish identifiable visa documents, passport details, financial records or unredacted interview material.
- GenAI may assist with extraction and coding, but every factual claim requires human verification and a traceable source.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m visa_research.cli list-sources
python -m visa_research.cli ingest-pdf --source home_affairs_br0097_dec_2025
python -m visa_research.cli validate
```

The first official source is the Home Affairs BR0097 PDF report at 31 December 2025, linked from the official Study visa statistics page. The PDF ingestion downloads the report, extracts page-labelled text and records a SHA-256 checksum and retrieval manifest. It does not pretend that every PDF table can be parsed reliably; numeric observations must be checked against the original report page.

## First research dataset

The initial unit of analysis is an **aggregate reporting observation**, not an individual visa application.

Proposed dimensions:
- reporting period and period type
- citizenship / country of citizenship
- location at application (offshore/onshore/unknown)
- visa program / subclass
- education sector
- measure (applications lodged, decisions, grants, refusals, grant rate, refusal rate)
- value, unit, source table and source file

A grant/refusal rate must only be calculated from matching decision counts for the same dimensions and period. Do not calculate a refusal rate using applications lodged as the denominator.

## Repository map

```text
config/                 Source registry and ingestion settings
data/raw/               Immutable downloaded source files (gitignored)
data/processed/         Normalised outputs (gitignored)
data/sample/            Small, synthetic examples only
docs/                   Methodology, data dictionary, ethics
src/visa_research/      Download, parse, normalise, validate, CLI
stories/dipak/          Consent workflow and first-person interview kit
tests/                  Automated checks
reports/                Published, cited research outputs
```

## Data handling

Raw and processed data are excluded from Git by default. Only publish aggregate, legally reusable data and synthetic test fixtures. Keep interview recordings, transcripts, consent forms and supporting documents outside this repository in access-controlled storage.

## Status

- [x] Repository skeleton and initial schema
- [x] Config-driven ingestion and validation scaffold
- [ ] Verify and register direct official source files
- [ ] First real official dataset ingestion
- [ ] Dipak interview, consent and fact-check
- [ ] First reproducible dashboard/report
