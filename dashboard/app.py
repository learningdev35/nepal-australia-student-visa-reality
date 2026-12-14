
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Nepal Student Visa Monitor",
    page_icon="🇳🇵",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SOURCE_URL = (
    "https://uniquemigration.com.au/"
    "student-visa-refusal-tracker/"
)

# ==========================================
# 2. DASHBOARD STYLING
# ==========================================

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
[data-testid="stMetric"] {
    border: 1px solid #d1d5db;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricValue"] {
    font-size: 34px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. LOAD DATA
# ==========================================

@st.cache_data(ttl=300)
def load_data():
    decisions = pd.read_csv(
        DATA / "visa_decisions.csv"
    )

    states = pd.read_csv(
        DATA / "provider_state_rates.csv"
    )

    decisions["total_decisions"] = (
        decisions["grants"] +
        decisions["refusals"]
    )

    return decisions, states

try:
    df, states = load_data()

except Exception as error:
    st.error(f"Unable to load research data: {error}")
    st.stop()

# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================

def format_count(value):
    if pd.isna(value):
        return "Unavailable"
    return f"{int(value):,}"

def format_rate(value):
    if pd.isna(value):
        return "Unavailable"
    return f"{value:.1f}%"

# ==========================================
# 5. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.title("🇳🇵 Visa Monitor")

    st.caption(
        "Independent research and transparency"
    )

    page = st.radio(
        "Dashboard navigation",
        [
            "Executive Overview",
            "Country Comparison",
            "Year-on-Year Analysis",
            "Australian States",
            "Explore Research Data",
            "Research Methodology"
        ]
    )

    st.divider()

    include_pending = st.checkbox(
        "Include figures pending verification",
        value=False
    )

    st.info(
        "Latest reporting period in this "
        "research snapshot: 31 October 2026."
    )

    st.markdown(
        f"[View published data source]({SOURCE_URL})"
    )

# Exclude unverified figures by default

if include_pending:
    research = df.copy()
    st.warning(
        "Figures pending verification are enabled."
    )
else:
    research = df[
        df["verification"] != "Pending verification"
    ].copy()

# ==========================================
# 6. DASHBOARD HEADER
# ==========================================

st.title("🇳🇵🇦🇺 NEPAL STUDENT VISA MONITOR")

st.caption(
    "Australia | Subclass 500 | "
    "Research snapshot through 31 October 2026"
)

st.markdown(
    "An independent, evidence-based initiative "
    "examining student visa outcomes, "
    "international education and transparency."
)

st.divider()

# ==========================================
# 7. EXECUTIVE OVERVIEW
# ==========================================

if page == "Executive Overview":

    st.subheader("Executive overview")

    nepal = research[
        (research["country"] == "Nepal") &
        (research["period"] == "Jul-Oct 2026") &
        (research["sector"] == "Higher Education") &
        (research["location"] == "Offshore")
    ].iloc[0]

    annual = research[
        (research["country"] == "Nepal") &
        (research["period"] == "FY2025-26")
    ]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Nepal offshore HE refusal rate",
        format_rate(nepal["refusal_rate"])
    )

    col2.metric(
        "Visa refusals",
        format_count(nepal["refusals"])
    )

    col3.metric(
        "Visa grants",
        format_count(nepal["grants"])
    )

    col4.metric(
        "Total decisions",
        format_count(nepal["total_decisions"])
    )

    st.caption(
        "Nepali primary applicants, offshore higher "
        "education, July-October 2026."
    )

    if not annual.empty:
        st.metric(
            "Provisional FY2025-26 refusal estimate",
            format_rate(
                annual.iloc[0]["refusal_rate"]
            )
        )
        st.caption("Pending source verification.")

    st.divider()

    st.subheader("Explore visa outcomes")

    options = research.copy()

    options["label"] = (
        options["country"] + " | " +
        options["period"] + " | " +
        options["sector"] + " | " +
        options["location"]
    )

    labels = options["label"].tolist()

    default_label = (
        "Nepal | Jul-Oct 2026 | "
        "Higher Education | Offshore"
    )

    selected = st.selectbox(
        "Select an applicant cohort",
        labels,
        index=labels.index(default_label)
    )

    row = options[
        options["label"] == selected
    ].iloc[0]

    left, right = st.columns([1, 1])

    with left:

        outcomes = pd.DataFrame({
            "Outcome": ["Granted", "Refused"],
            "Percentage": [
                row["grant_rate"],
                row["refusal_rate"]
            ]
        })

        fig = px.pie(
            outcomes,
            names="Outcome",
            values="Percentage",
            hole=0.65,
            color="Outcome",
            color_discrete_map={
                "Granted": "#16a34a",
                "Refused": "#dc2626"
            }
        )

        fig.update_traces(
            textinfo="label+percent"
        )

        fig.update_layout(
            title="Visa decision outcomes",
            height=400
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.metric(
            "Refusal rate",
            format_rate(row["refusal_rate"])
        )

        st.metric(
            "Grant rate",
            format_rate(row["grant_rate"])
        )

        st.metric(
            "Total decisions",
            format_count(row["total_decisions"])
        )

        st.caption(row["verification"])

    st.divider()

    st.subheader("Refusal-rate comparison")

    comparison = research[
        research["period"].isin(
            ["Jul-Oct 2026", "FY2025-26"]
        )
    ].copy()

    comparison["Cohort"] = (
        comparison["country"] + " | " +
        comparison["sector"] + " | " +
        comparison["period"]
    )

    fig = px.bar(
        comparison.sort_values("refusal_rate"),
        x="refusal_rate",
        y="Cohort",
        orientation="h",
        color="country",
        text="refusal_rate",
        labels={
            "refusal_rate": "Refusal rate (%)"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="auto"
    )

    fig.update_xaxes(range=[0, 100])

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.warning(
        "This comparison includes different cohorts "
        "and periods. It is not a single time series."
    )

# ==========================================
# 8. COUNTRY COMPARISON
# ==========================================

elif page == "Country Comparison":

    st.header("International country comparison")

    period = st.selectbox(
        "Reporting period",
        ["Jul-Oct 2026", "Jul-Oct 2025"]
    )

    filtered = research[
        (research["period"] == period) &
        (research["sector"] == "Higher Education") &
        (research["location"] == "Offshore") &
        (research["applicant_scope"] == "Primary")
    ]

    countries = st.multiselect(
        "Select countries",
        filtered["country"].unique().tolist(),
        default=filtered["country"].unique().tolist()
    )

    filtered = filtered[
        filtered["country"].isin(countries)
    ]

    measure = st.radio(
        "Select measurement",
        ["Refusal rate", "Grant rate"],
        horizontal=True
    )

    column = (
        "refusal_rate"
        if measure == "Refusal rate"
        else "grant_rate"
    )

    if filtered.empty:
        st.info("Select at least one country.")
    else:

        fig = px.bar(
            filtered,
            x="country",
            y=column,
            color="country",
            text=column,
            labels={
                column: measure + " (%)",
                "country": "Citizenship"
            }
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%"
        )

        fig.update_yaxes(range=[0, 100])

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Comparable cohort: offshore higher education "
        "primary applicants."
    )

# ==========================================
# 9. YEAR-ON-YEAR ANALYSIS
# ==========================================

elif page == "Year-on-Year Analysis":

    st.header("Year-on-year visa outcomes")

    filtered = research[
        (research["sector"] == "Higher Education") &
        (research["location"] == "Offshore") &
        (research["period"].isin(
            ["Jul-Oct 2025", "Jul-Oct 2026"]
        ))
    ]

    country = st.selectbox(
        "Select citizenship",
        filtered["country"].unique().tolist()
    )

    filtered = filtered[
        filtered["country"] == country
    ].sort_values("period")

    previous = filtered[
        filtered["period"] == "Jul-Oct 2025"
    ].iloc[0]

    current = filtered[
        filtered["period"] == "Jul-Oct 2026"
    ].iloc[0]

    change = (
        current["grant_rate"] -
        previous["grant_rate"]
    )

    a, b, c = st.columns(3)

    a.metric(
        "2025 grant rate",
        format_rate(previous["grant_rate"])
    )

    b.metric(
        "2026 grant rate",
        format_rate(current["grant_rate"])
    )

    c.metric(
        "Grant-rate change",
        f"{change:+.1f} pp"
    )

    chart_data = filtered.melt(
        id_vars=["period"],
        value_vars=["grant_rate", "refusal_rate"],
        var_name="Outcome",
        value_name="Percentage"
    )

    chart_data["Outcome"] = (
        chart_data["Outcome"].map({
            "grant_rate": "Granted",
            "refusal_rate": "Refused"
        })
    )

    fig = px.bar(
        chart_data,
        x="period",
        y="Percentage",
        color="Outcome",
        barmode="group",
        text="Percentage",
        color_discrete_map={
            "Granted": "#16a34a",
            "Refused": "#dc2626"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%"
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# 10. AUSTRALIAN STATES
# ==========================================

elif page == "Australian States":

    st.header("Australian provider-state analysis")

    st.caption(
        "Nepali offshore higher education "
        "primary applicants."
    )

    minimum = st.slider(
        "Minimum decisions in 2026",
        min_value=50,
        max_value=1000,
        value=50,
        step=50
    )

    filtered = states[
        states["decisions_2026"] >= minimum
    ].copy()

    filtered["change_pp"] = (
        filtered["grant_rate_2026"] -
        filtered["grant_rate_2025"]
    )

    chart_data = filtered.melt(
        id_vars=["state"],
        value_vars=[
            "grant_rate_2025",
            "grant_rate_2026"
        ],
        var_name="Year",
        value_name="Grant rate"
    )

    chart_data["Year"] = chart_data["Year"].map({
        "grant_rate_2025": "2025",
        "grant_rate_2026": "2026"
    })

    fig = px.bar(
        chart_data,
        x="state",
        y="Grant rate",
        color="Year",
        barmode="group",
        text="Grant rate",
        color_discrete_map={
            "2025": "#2563eb",
            "2026": "#dc2626"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%"
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Provider registration state is not necessarily "
        "the student's campus location. These statistics "
        "do not establish the cause of visa refusals."
    )

# ==========================================
# 11. EXPLORE RESEARCH DATA
# ==========================================

elif page == "Explore Research Data":

    st.header("Research data explorer")

    country = st.selectbox(
        "Citizenship",
        ["All"] +
        sorted(research["country"].unique().tolist())
    )

    period = st.selectbox(
        "Reporting period",
        ["All"] +
        sorted(research["period"].unique().tolist())
    )

    filtered = research.copy()

    if country != "All":
        filtered = filtered[
            filtered["country"] == country
        ]

    if period != "All":
        filtered = filtered[
            filtered["period"] == period
        ]

    st.metric("Available records", len(filtered))

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download filtered research data",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="visa_research.csv",
        mime="text/csv"
    )

    st.download_button(
        "Download provider-state data",
        states.to_csv(index=False).encode("utf-8"),
        file_name="provider_state_rates.csv",
        mime="text/csv"
    )

# ==========================================
# 12. RESEARCH METHODOLOGY
# ==========================================

elif page == "Research Methodology":

    st.header("Research methodology and sources")

    st.markdown("""
    ### Research objective

    To improve public understanding of Australian
    student visa outcomes involving Nepali applicants.

    ### Refusal-rate calculation
    """)

    st.latex(
        r"Refusal\ Rate = "
        r"\frac{Refusals}{Grants + Refusals}"
        r"\times 100"
    )

    st.markdown("""
    ### Data limitations

    - This is a curated research snapshot.
    - Figures are not a live government data feed.
    - Missing counts are not estimated.
    - Pending-verification records are excluded by default.
    - Different cohorts must not be aggregated.
    - Aggregate data cannot explain individual decisions.
    - Recent published statistics may be revised.

    ### Primary data publisher

    Australian Department of Home Affairs.

    ### Secondary analysis

    Unique Education & Migration, analysis of
    Home Affairs BP0015 student visa data,
    updated 10 December 2026.

    ### Data privacy

    No identifiable student records or confidential
    visa documents are published in this dashboard.
    """)

    st.markdown(
        f"[Secondary research source]({SOURCE_URL})"
    )

    st.markdown(
        "[Official Home Affairs statistics]"
        "(https://www.homeaffairs.gov.au/"
        "research-and-statistics/statistics/"
        "visa-statistics/study)"
    )

    st.markdown(
        "[Open-source GitHub repository]"
        "(https://github.com/learningdev35/"
        "nepal-australia-student-visa-reality)"
    )

# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "Nepal Student Visa Monitor | "
    "Independent open-source research | "
    "Not affiliated with the Australian Government | "
    "Research snapshot: 31 October 2026"
)
