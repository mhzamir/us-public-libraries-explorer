# 📚 U.S. Public Libraries Explorer

An interactive data-science app for exploring America's public libraries —
visits, circulation, Wi-Fi sessions, programs, attendance, and funding —
built with **Python, Streamlit, pandas, and Plotly**.

**Live app:** https://us-public-libraries-explorer.streamlit.app/

## What it does

- **Overview** — U.S. choropleth map and top-15 ranking for any metric,
  with a per-1,000-people-served toggle for fair state comparisons.
- **Compare states** — pick up to 6 states and compare visits, circulation,
  Wi-Fi, programs, attendance, and revenue per 1,000 people served.
- **Library finder** — search 9,040 library systems by name or city,
  see a visits-vs-circulation scatter plot, and download filtered CSV data.
- **Insights** — funding sources (local/state/federal/other),
  physical vs. electronic circulation, and most-visited systems.

## Data

- **Source:** Institute of Museum and Library Services (IMLS),
  [Public Libraries Survey (PLS) FY 2024](https://www.imls.gov/research-evaluation/surveys/public-libraries-survey-pls),
  public-use data file (no license required).
- **Coverage:** 9,040 public library systems meeting the federal (FSCS)
  public-library definition, across 50 states, DC, and territories.
- **Cleaning:** `src/prepare_data.py` documents the pipeline — IMLS
  missing/not-reported codes (-1, -3) become blank and are excluded from
  totals; reporting counts are shown in the app. Some states (including
  Illinois) did not report circulation in FY 2024.
- Fiscal-year reporting periods vary by state.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

```
app.py                          # Streamlit dashboard
data/libraries_fy2024.csv       # cleaned FY 2024 dataset (9,040 systems)
src/prepare_data.py             # reproducible data-cleaning pipeline
tests/test_data.py              # data sanity checks
```

## Why this project

Public libraries are essential civic infrastructure, but their data is
hard for the public to explore. This app turns the federal survey into
maps and comparisons anyone can use — for research, teaching, advocacy,
and better local decisions.

Built by **Hassan Zamir**. MIT License.
