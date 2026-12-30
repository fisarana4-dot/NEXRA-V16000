from __future__ import annotations
import pandas as pd
def draft_email(row: dict, offer: str) -> dict:
    name = str(row.get("Company", "Team")).strip()
    subj = f"Quick question for {name} - {offer}"
    body = f"Hi {name},\n\nWe help with {offer}. Open to a quick chat?\n"
    return {"to": row.get("Email", ""), "subject": subj, "body": body}
def draft_from_df(df: pd.DataFrame, offer: str) -> list[dict]:
    return [draft_email(r, offer) for r in df.to_dict("records")]
