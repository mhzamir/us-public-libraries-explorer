from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data" / "libraries_fy2024.csv"


def test_dataset_shape_and_coverage():
    df = pd.read_csv(DATA)
    assert len(df) == 9040
    assert df["state"].nunique() == 56
    assert df["visits"].sum() > 800_000_000
    chicago = df[(df["library"] == "Chicago Public Library") & (df["state"] == "IL")]
    assert len(chicago) == 1
    assert chicago.iloc[0]["outlets"] == 81
