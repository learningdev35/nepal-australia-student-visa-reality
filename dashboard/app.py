
from pathlib import Path

import pandas as pd
import streamlit as st

# ----------------------------------
# Dashboard configuration
# ----------------------------------

st.set_page_config(
    page_title="Nepal Australia Student Visa Reality",
    page_icon="🇳🇵",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]

SAMPLE_FILE = (
    ROOT
    / "data"
    / "sample"
    / "initial_official_observations.csv"
)

# ----------------------------------
# Dashboard heading
# ----------------------------------

st.title("🇳🇵🇦🇺 Nepal–Australia Student Visa Reality")
st.subheader("Evidence-based research and public transparency")

st.markdown(
    """
    An independent research project examining Australian
    student visa statistics, application outcomes and
    individual student experiences involving Nepal.
    """
)

st.divider()

# ----------------------------------
# Load research data
# ----------------------------------

@st.cache_data
def load_data():
    if SAMPLE_FILE.exists():
        return pd.read_csv(SAMPLE_FILE)

    return pd.DataFrame()

df = load_data()

# ----------------------------------
# Dashboard overview
# ----------------------------------

if df.empty:
    st.warning(
        "No sample observations found. "
        "Please check the data/sample folder."
    )
else:
    col1, col2, col3 = st.columns(3)

    col1.metric("Research records", len(df))
    col2.metric("Data columns", len(df.columns))
    col3.metric("Data source", "Research dataset")

    st.divider()

    st.subheader("Research data")

    st.caption(
        "These are the observations currently available "
        "in the repository. They are not automatically "
        "a visa refusal-rate calculation."
    )

    search = st.text_input(
        "Search the available records"
    )

    if search:
        filtered = df[
            df.astype(str)
            .apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            )
            .any(axis=1)
        ]
    else:
        filtered = df

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download displayed data",
        data=csv,
        file_name="nepal_visa_research.csv",
        mime="text/csv"
    )

# ----------------------------------
# Research methodology
# ----------------------------------

st.divider()

st.subheader("Important research disclaimer")

st.info(
    """
    Application lodgements and visa grants are different
    statistical measures. They must not be subtracted to
    calculate refusals or treated as a refusal rate.

    Refusal rates should only be calculated using matching
    decision counts and clearly defined applicant cohorts.
    """
)

st.caption(
    "Independent research project | Nepal–Australia "
    "Student Visa Reality"
)
