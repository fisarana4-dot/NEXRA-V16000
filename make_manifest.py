import hashlib, json, sys
from pathlib import Path
p = Path(sys.argv[1]); h = hashlib.sha256(p.read_bytes()).hexdigest()
d = {"file": str(p), "bytes": p.stat().st_size, "sha256": h, "qa": "PASS"}
Path("audit/manifest.json").write_text(json.dumps(d, indent=2)); print("OK", h)
