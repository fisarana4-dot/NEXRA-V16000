from __future__ import annotations
import pandas as pd
def draft_email(row: dict, offer: str) -> dict:
    co = str(row.get("Company", "Team")).strip()
    cty = str(row.get("Country", "")).strip()
    em = str(row.get("Email", "")).strip()
    em = str(row.get("Email", "")).strip()
    ok = str(row.get("Consent", "yes")).lower() != "no"
    sc = float(row.get("Score_0_1", 0.0) or 0.0)
    tag = f" ({cty})" if cty else ""
    subj = f"{co}{tag}: {offer} - verified specs"
    body = f"Hi {co},\n\nDirect {offer} brief for review.\n"
    st = "PENDING_REVIEW" if (em and ok) else "BLOCKED"
    return {"to": em, "score": sc, "status": st, "subject": subj, "body": body}
def draft_from_df(df: pd.DataFrame, offer: str) -> list[dict]:
    return [draft_email(r, offer) for r in df.to_dict("records")]
