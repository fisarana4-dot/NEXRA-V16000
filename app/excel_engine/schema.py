from __future__ import annotations
import pandas as pd
ALIASES = {"company": "Company", "email": "Email"}
def normalize_headers(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=ALIASES)
def score_to_unit(df: pd.DataFrame) -> pd.DataFrame:
    s = pd.to_numeric(df.get("Score_100"), errors="coerce")
    return df.assign(Score_0_1=s / 100.0)
