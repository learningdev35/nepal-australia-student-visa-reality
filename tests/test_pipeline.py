import pandas as pd
import pytest
from pathlib import Path
from visa_research.ingest import normalise_frame

def test_normalise_requires_explicit_mapping(tmp_path):
    with pytest.raises(ValueError, match="mapping is incomplete"):
        normalise_frame(pd.DataFrame({"A": [1]}), {}, "demo", tmp_path / "demo.csv")

def test_normalise_maps_explicit_columns(tmp_path):
    mapping = {
        "period_start": "start", "period_end": "end", "period_type": "ptype",
        "citizenship": "country", "application_location": "location",
        "visa_subclass": "subclass", "education_sector": "sector",
        "measure": "measure", "value": "count", "unit": "unit",
        "source_table": "table"
    }
    frame = pd.DataFrame({v: ["x"] for v in mapping.values()})
    frame["count"] = ["12"]
    out = normalise_frame(frame, {"column_mapping": mapping}, "demo", tmp_path / "demo.csv")
    assert out.loc[0, "value"] == 12
    assert out.loc[0, "citizenship"] == "x"
