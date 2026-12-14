"""Config-driven ingestion for official aggregate visa statistics."""
from __future__ import annotations
import hashlib
import os
from pathlib import Path
from urllib.parse import urlparse
import requests
import yaml
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "sources.yml"
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

REQUIRED_FIELDS = [
    "period_start", "period_end", "period_type", "citizenship",
    "application_location", "visa_subclass", "education_sector",
    "measure", "value", "unit", "source_id", "source_table",
    "source_file", "retrieved_at"
]

def load_registry(path: Path = CONFIG) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def download_source(source_id: str, registry_path: Path = CONFIG) -> Path:
    registry = load_registry(registry_path).get("sources", {})
    if source_id not in registry:
        raise KeyError(f"Unknown source_id: {source_id}")
    cfg = registry[source_id]
    url = cfg.get("direct_file_url")
    if not cfg.get("enabled") or not url:
        raise ValueError(
            f"{source_id} is not enabled. Verify the official release and set "
            "enabled=true plus a direct_file_url in config/sources.yml."
        )
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Only HTTPS source URLs are accepted.")
    suffix = Path(parsed.path).suffix.lower()
    if suffix not in {".csv", ".xlsx", ".xls", ".zip", ".pdf"}:
        raise ValueError(f"Unsupported or unrecognised file extension: {suffix}")
    RAW.mkdir(parents=True, exist_ok=True)
    target = RAW / f"{source_id}{suffix}"
    headers = {"User-Agent": os.getenv(
        "USER_AGENT",
        "nepal-australia-student-visa-research/0.1 (research)"
    )}
    response = requests.get(
        url, headers=headers,
        timeout=int(os.getenv("DOWNLOAD_TIMEOUT_SECONDS", "60"))
    )
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "").lower()
    if "text/html" in content_type:
        raise ValueError("URL returned HTML, not a data file. Use a verified direct file URL.")
    target.write_bytes(response.content)
    if target.stat().st_size == 0:
        target.unlink(missing_ok=True)
        raise ValueError("Downloaded file is empty.")
    return target

def read_source(path: Path, cfg: dict) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path, header=int(cfg.get("header_row", 0)))
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(
            path, sheet_name=cfg.get("sheet_name") or 0,
            header=int(cfg.get("header_row", 0))
        )
    raise ValueError("ZIP files must be extracted and registered to a specific CSV/XLSX first.")

def normalise_frame(frame: pd.DataFrame, cfg: dict, source_id: str, source_path: Path) -> pd.DataFrame:
    """Map source columns into the stable long-form schema.

    Mapping format: canonical_field: source_column_name.
    This intentionally refuses to guess column meanings.
    """
    mapping = cfg.get("column_mapping") or {}
    missing = [field for field in REQUIRED_FIELDS if field not in {
        "source_id", "source_file", "retrieved_at"
    } and field not in mapping]
    if missing:
        raise ValueError(
            "Source mapping is incomplete for canonical fields: "
            + ", ".join(missing)
            + ". Inspect the official workbook and explicitly map columns."
        )
    out = pd.DataFrame()
    for canonical, source_col in mapping.items():
        if source_col not in frame.columns:
            raise ValueError(f"Mapped source column not found: {source_col!r}")
        out[canonical] = frame[source_col]
    out["source_id"] = source_id
    out["source_file"] = source_path.name
    out["retrieved_at"] = pd.Timestamp.now(tz="UTC").isoformat()
    for col in REQUIRED_FIELDS:
        if col not in out:
            out[col] = pd.NA
    out["value"] = pd.to_numeric(out["value"], errors="coerce")
    return out[REQUIRED_FIELDS]

def ingest(source_id: str, registry_path: Path = CONFIG) -> tuple[Path, Path]:
    registry = load_registry(registry_path).get("sources", {})
    if source_id not in registry:
        raise KeyError(f"Unknown source_id: {source_id}")
    cfg = registry[source_id]
    raw_path = download_source(source_id, registry_path)
    frame = read_source(raw_path, cfg)
    normalised = normalise_frame(frame, cfg, source_id, raw_path)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    output = PROCESSED / f"{source_id}.parquet"
    normalised.to_parquet(output, index=False)
    manifest = PROCESSED / f"{source_id}.manifest.json"
    import json
    manifest.write_text(json.dumps({
        "source_id": source_id,
        "publisher": cfg.get("publisher"),
        "title": cfg.get("title"),
        "landing_page": cfg.get("landing_page"),
        "download_url": cfg.get("direct_file_url"),
        "raw_file": raw_path.name,
        "sha256": sha256_file(raw_path),
        "rows": int(len(normalised)),
        "columns": list(normalised.columns),
        "retrieved_at": pd.Timestamp.now(tz="UTC").isoformat(),
    }, indent=2), encoding="utf-8")
    return output, manifest


def extract_pdf_report(source_id: str, registry_path: Path = CONFIG) -> tuple[Path, Path]:
    """Download a verified official PDF and extract page-labelled text for research.

    This is a source-ingestion stage, not a claim that PDF tables were perfectly
    machine-parsed. Researchers must verify every numeric transcription against
    the original page before publishing derived observations.
    """
    import fitz
    import json
    registry = load_registry(registry_path).get("sources", {})
    if source_id not in registry:
        raise KeyError(f"Unknown source_id: {source_id}")
    cfg = registry[source_id]
    if cfg.get("expected_format") != "pdf":
        raise ValueError(f"{source_id} is not configured as a PDF source.")
    pdf_path = download_source(source_id, registry_path)
    doc = fitz.open(pdf_path)
    chunks = []
    for page_index, page in enumerate(doc):
        chunks.append(f"\\n\\n===== PDF PAGE {page_index + 1} =====\\n\\n{page.get_text('text')}")
    RAW.mkdir(parents=True, exist_ok=True)
    text_path = RAW / f"{source_id}.txt"
    text_path.write_text("\\n".join(chunks), encoding="utf-8")
    manifest_path = RAW / f"{source_id}.manifest.json"
    manifest_path.write_text(json.dumps({
        "source_id": source_id,
        "publisher": cfg.get("publisher"),
        "title": cfg.get("title"),
        "landing_page": cfg.get("landing_page"),
        "download_url": cfg.get("direct_file_url"),
        "report_id": cfg.get("report_id"),
        "reporting_cutoff": cfg.get("reporting_cutoff"),
        "raw_pdf": pdf_path.name,
        "raw_pdf_sha256": sha256_file(pdf_path),
        "extracted_text": text_path.name,
        "page_count": len(doc),
        "extraction_method": "PyMuPDF page text extraction; table values require manual verification",
        "retrieved_at": pd.Timestamp.now(tz="UTC").isoformat()
    }, indent=2), encoding="utf-8")
    return text_path, manifest_path
