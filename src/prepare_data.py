"""Download IMLS PLS FY2024 public-use data and build the cleaned CSV.

Source: https://www.imls.gov/research-evaluation/surveys/public-libraries-survey-pls
Run: python src/prepare_data.py
"""
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

URL = "https://www.imls.gov/sites/default/files/2026-06/pls_fy2024_csv.zip"
OUT = Path(__file__).resolve().parents[1] / "data" / "libraries_fy2024.csv"

COLUMNS = {
    "LIBNAME": "library", "CITY": "city", "STABR": "state", "CNTY": "county",
    "POPU_LSA": "population_served", "CENTLIB": "central_libraries",
    "BRANLIB": "branch_libraries", "BKMOB": "bookmobiles", "VISITS": "visits",
    "TOTCIR": "total_circulation", "PHYSCIR": "physical_circulation",
    "ELMATCIR": "electronic_circulation", "WIFISESS": "wifi_sessions",
    "GPTERMS": "public_computers", "TOTPRO": "programs",
    "TOTATTEN": "program_attendance", "REGBOR": "registered_borrowers",
    "TOTSTAFF": "total_staff", "LIBRARIA": "librarians",
    "LOCGVT": "local_revenue", "STGVT": "state_revenue",
    "FEDGVT": "federal_revenue", "OTHINCM": "other_revenue",
    "TOTINCM": "total_revenue", "TOTOPEXP": "total_expenditures",
    "BKVOL": "print_volumes", "EBOOK_AE": "ebooks", "HRS_OPEN": "hours_open",
    "LATITUDE": "latitude", "LONGITUD": "longitude",
}


def main() -> None:
    raw = requests.get(URL, timeout=120).content
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = [n for n in z.namelist() if n.endswith("AE_pud24i.csv")][0]
        ae = pd.read_csv(z.open(name), low_memory=False, encoding="latin1")
    ae = ae[ae["C_FSCS"] == "Y"]  # federal public-library definition only
    df = ae[list(COLUMNS)].rename(columns=COLUMNS)
    for col in df.columns:
        if col not in ("library", "city", "state", "county"):
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df.loc[df[col] < 0, col] = np.nan  # -1/-3 = missing / not reported
    df["outlets"] = df["central_libraries"].fillna(0) + df["branch_libraries"].fillna(0)
    df["library"] = df["library"].str.title()
    df["city"] = df["city"].str.title()
    df = df.sort_values(["state", "library"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df):,} systems to {OUT}")


if __name__ == "__main__":
    main()
