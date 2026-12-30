from __future__ import annotations
import hashlib, json
from pathlib import Path
from openpyxl import load_workbook
def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
def write_manifest(xlsx: Path, out: Path) -> dict:
    wb = load_workbook(xlsx, read_only=True)
    rows = {n: wb[n].max_row - 1 for n in wb.sheetnames}
    data = {"file": str(xlsx), "sha256": sha256_file(xlsx), "sheets": rows}
    out.write_text(json.dumps(data, indent=2)); return data
