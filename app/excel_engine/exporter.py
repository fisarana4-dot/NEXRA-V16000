from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
def run_job(job_path: Path, write_manifest_fn) -> dict:
    job = json.loads(job_path.read_text())
    out = Path(job["output_xlsx"]); out.parent.mkdir(parents=True, exist_ok=True)
    frames = [pd.read_csv(f) for f in job["input_files"]]
    df = pd.concat(frames, ignore_index=True)
    with pd.ExcelWriter(out, engine="openpyxl") as w:
        df.to_excel(w, sheet_name="Summary", index=False)
    return write_manifest_fn(out, out.with_suffix(".manifest.json"))
