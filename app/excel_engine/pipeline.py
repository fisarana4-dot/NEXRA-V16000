from __future__ import annotations
import pandas as pd
def route_consent(df: pd.DataFrame) -> str:
    c = str(df.get("consent", "")).strip().lower()
    return "QUARANTINE" if c == "no" else "READY"
def group_totals(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    cols = [c for c in cols if c in df.columns]
    return df.groupby(cols, dropna=False).size().reset_index(name="rows")
