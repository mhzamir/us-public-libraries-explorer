"""U.S. Public Libraries Explorer — IMLS Public Libraries Survey FY 2024."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "libraries_fy2024.csv"
SOURCE_URL = "https://www.imls.gov/research-evaluation/surveys/public-libraries-survey-pls"

STATE_NAMES = {
    "AK": "Alaska", "AL": "Alabama", "AR": "Arkansas", "AS": "American Samoa",
    "AZ": "Arizona", "CA": "California", "CO": "Colorado", "CT": "Connecticut",
    "DC": "District of Columbia", "DE": "Delaware", "FL": "Florida", "GA": "Georgia",
    "GU": "Guam", "HI": "Hawaii", "IA": "Iowa", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "MA": "Massachusetts", "MD": "Maryland", "ME": "Maine", "MI": "Michigan",
    "MN": "Minnesota", "MO": "Missouri", "MP": "Northern Mariana Islands",
    "MS": "Mississippi", "MT": "Montana", "NC": "North Carolina", "ND": "North Dakota",
    "NE": "Nebraska", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
    "NV": "Nevada", "NY": "New York", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "PR": "Puerto Rico", "RI": "Rhode Island",
    "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas",
    "UT": "Utah", "VA": "Virginia", "VI": "U.S. Virgin Islands", "VT": "Vermont",
    "WA": "Washington", "WI": "Wisconsin", "WV": "West Virginia", "WY": "Wyoming",
}

METRICS = {
    "Library visits": "visits",
    "Total circulation": "total_circulation",
    "Electronic circulation": "electronic_circulation",
    "Wi-Fi sessions": "wifi_sessions",
    "Programs offered": "programs",
    "Program attendance": "program_attendance",
    "Registered borrowers": "registered_borrowers",
    "Total revenue ($)": "total_revenue",
    "Library outlets": "outlets",
    "Population served": "population_served",
}

st.set_page_config(page_title="U.S. Public Libraries Explorer", page_icon="📚", layout="wide")

st.markdown(
    """
    <style>
    .hero {background: linear-gradient(120deg,#0b3c5d,#1d7874); color:white;
           padding:2rem 2.2rem; border-radius:18px; margin-bottom:1.2rem;}
    .hero h1 {color:white; margin:0 0 .4rem 0; font-size:2.3rem;}
    .hero p {margin:0; opacity:.92; font-size:1.05rem;}
    div[data-testid="stMetric"] {background:rgba(29,120,116,.08); border:1px solid rgba(29,120,116,.25);
           padding:.8rem 1rem; border-radius:14px;}
    </style>
    <div class="hero">
      <h1>📚 U.S. Public Libraries Explorer</h1>
      <p>Explore visits, circulation, Wi-Fi, programs, and funding for public library
      systems across the United States — official IMLS Public Libraries Survey, FY 2024.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    df["state_name"] = df["state"].map(STATE_NAMES).fillna(df["state"])
    return df


df = load_data()

# ---------- Sidebar filters ----------
st.sidebar.header("🔎 Explore")
state_choice = st.sidebar.selectbox(
    "State / territory",
    ["All states & territories"] + sorted(df["state_name"].unique()),
)
metric_label = st.sidebar.selectbox("Metric", list(METRICS))
metric = METRICS[metric_label]
per_capita = st.sidebar.toggle("Per 1,000 people served", value=False)
st.sidebar.caption(
    "Data: IMLS Public Libraries Survey FY 2024 (public-use file). "
    "Systems not meeting the federal public-library definition are excluded. "
    "Missing / not-reported values are excluded from totals."
)
st.sidebar.markdown(f"[Official source: IMLS PLS]({SOURCE_URL})")

view = df if state_choice == "All states & territories" else df[df["state_name"] == state_choice]

# ---------- Headline stats (derived from data) ----------
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Library systems", f"{len(view):,}")
c2.metric("Library outlets", f"{view['outlets'].sum():,.0f}")
c3.metric("Visits (FY 2024)", f"{view['visits'].sum()/1e6:,.0f}M")
c4.metric("Programs offered", f"{view['programs'].sum()/1e6:,.1f}M")
c5.metric("Wi-Fi sessions", f"{view['wifi_sessions'].sum()/1e6:,.0f}M")

tab_overview, tab_compare, tab_finder, tab_insights = st.tabs(
    ["🗺️ Overview", "⚖️ Compare states", "🔍 Library finder", "💡 Insights"]
)

# ---------- Overview ----------
with tab_overview:
    by_state = (
        df.groupby(["state", "state_name"], as_index=False)
        .agg(value=(metric, "sum"), population=("population_served", "sum"),
             systems=("library", "count"), reporting=(metric, "count"))
    )
    if per_capita:
        by_state["value"] = by_state["value"] / by_state["population"] * 1000
    by_state = by_state.sort_values("value", ascending=False)
    suffix = " per 1,000 people served" if per_capita else ""

    left, right = st.columns([3, 2])
    with left:
        fig = px.choropleth(
            by_state, locations="state", locationmode="USA-states", color="value",
            scope="usa", hover_name="state_name",
            hover_data={"systems": True, "reporting": True, "value": ":,.0f"},
            color_continuous_scale="Teal", labels={"value": metric_label + suffix},
            title=f"{metric_label}{suffix} by state",
        )
        fig.update_layout(margin=dict(l=0, r=0, t=50, b=0), height=460)
        st.plotly_chart(fig, use_container_width=True)
    with right:
        top = by_state.head(15).sort_values("value")
        fig = px.bar(
            top, x="value", y="state_name", orientation="h",
            labels={"value": metric_label + suffix, "state_name": ""},
            title=f"Top 15 states — {metric_label}{suffix}",
            color="value", color_continuous_scale="Teal",
        )
        fig.update_layout(margin=dict(l=0, r=0, t=50, b=0), height=460,
                          coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        f"Based on {int(by_state['reporting'].sum()):,} of {len(df):,} library systems "
        f"reporting {metric_label.lower()} in FY 2024. Source: IMLS PLS FY 2024."
    )
    st.dataframe(
        by_state.rename(columns={"state_name": "State", "value": metric_label + suffix,
                                 "systems": "Systems", "reporting": "Reporting"}),
        use_container_width=True, hide_index=True,
    )

# ---------- Compare states ----------
with tab_compare:
    defaults = [s for s in ["Illinois", "California", "New York", "Texas", "Ohio"]
                if s in set(df["state_name"])]
    chosen = st.multiselect("Pick up to 6 states", sorted(df["state_name"].unique()),
                            default=defaults, max_selections=6)
    if chosen:
        comp = (
            df[df["state_name"].isin(chosen)]
            .groupby("state_name", as_index=False)
            .agg(systems=("library", "count"), outlets=("outlets", "sum"),
                 population=("population_served", "sum"), visits=("visits", "sum"),
                 circulation=("total_circulation", "sum"), wifi=("wifi_sessions", "sum"),
                 programs=("programs", "sum"), attendance=("program_attendance", "sum"),
                 revenue=("total_revenue", "sum"))
        )
        for col in ["visits", "circulation", "wifi", "programs", "attendance", "revenue"]:
            comp[col + "_per_1000"] = comp[col] / comp["population"] * 1000
        chart_metric = st.selectbox(
            "Compare by",
            ["visits_per_1000", "circulation_per_1000", "wifi_per_1000",
             "programs_per_1000", "attendance_per_1000", "revenue_per_1000"],
            format_func=lambda c: c.replace("_per_1000", "").title() + " per 1,000 people served",
        )
        fig = px.bar(comp.sort_values(chart_metric, ascending=False),
                     x="state_name", y=chart_metric, color="state_name",
                     labels={"state_name": "", chart_metric: chart_metric.replace("_", " ")},
                     title="Fair comparison: activity per 1,000 people served")
        fig.update_layout(showlegend=False, height=420)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(comp, use_container_width=True, hide_index=True)
        st.caption("Per-capita figures use each system's reported population of legal service area.")

# ---------- Library finder ----------
with tab_finder:
    query = st.text_input("Search by library or city name", placeholder="e.g. Chicago, Brooklyn, Austin…")
    found = view
    if query:
        mask = (found["library"].str.contains(query, case=False, na=False)
                | found["city"].str.contains(query, case=False, na=False))
        found = found[mask]
    st.write(f"**{len(found):,}** library systems match.")
    show_cols = ["library", "city", "state", "outlets", "population_served", "visits",
                 "total_circulation", "electronic_circulation", "wifi_sessions",
                 "programs", "program_attendance", "total_revenue"]
    st.dataframe(
        found.sort_values("visits", ascending=False)[show_cols].head(200),
        use_container_width=True, hide_index=True,
    )
    st.download_button(
        "⬇️ Download filtered data (CSV)",
        found.to_csv(index=False).encode("utf-8"),
        file_name="us_public_libraries_fy2024_filtered.csv", mime="text/csv",
    )

    scatter = found.dropna(subset=["visits", "total_circulation"])
    scatter = scatter[(scatter["visits"] > 0) & (scatter["total_circulation"] > 0)]
    if len(scatter) > 5:
        fig = px.scatter(
            scatter, x="visits", y="total_circulation", color="state_name",
            hover_name="library", hover_data=["city", "outlets"],
            log_x=True, log_y=True,
            labels={"visits": "Visits (log scale)",
                    "total_circulation": "Total circulation (log scale)"},
            title="Visits vs. circulation, one dot per library system",
        )
        fig.update_layout(height=480)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Note: some states (including Illinois) did not report circulation in FY 2024, "
                   "so those systems do not appear in this chart.")

# ---------- Insights ----------
with tab_insights:
    left, right = st.columns(2)
    with left:
        funding = pd.DataFrame({
            "Source": ["Local government", "State government", "Federal government", "Other"],
            "Revenue": [view["local_revenue"].sum(), view["state_revenue"].sum(),
                        view["federal_revenue"].sum(), view["other_revenue"].sum()],
        })
        fig = px.pie(funding, names="Source", values="Revenue", hole=0.45,
                     title="Where library operating revenue comes from")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        circ = pd.DataFrame({
            "Format": ["Physical", "Electronic"],
            "Circulation": [view["physical_circulation"].sum(),
                            view["electronic_circulation"].sum()],
        })
        fig = px.pie(circ, names="Format", values="Circulation", hole=0.45,
                     title="Physical vs. electronic circulation (reporting systems)")
        st.plotly_chart(fig, use_container_width=True)

    top_libs = view.nlargest(15, "visits")[["library", "city", "state", "visits"]]
    fig = px.bar(top_libs.sort_values("visits"), x="visits", y="library", orientation="h",
                 hover_data=["city", "state"], color="visits",
                 color_continuous_scale="Teal",
                 labels={"visits": "Visits", "library": ""},
                 title="Most-visited library systems")
    fig.update_layout(height=480, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.caption(
    f"Built by Hassan Zamir · Data: [IMLS Public Libraries Survey FY 2024]({SOURCE_URL}) "
    "(public-use file, federal public-library definition). Fiscal-year periods vary by state. "
    "Totals exclude missing/not-reported values; see reporting counts in each chart."
)
