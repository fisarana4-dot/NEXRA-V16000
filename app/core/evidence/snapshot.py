import hashlib, json, os

def _snapshot_paths(e, base_dir="snapshots"):
    from app.core.evidence.integrity.full_hash import full_evidence_hash
    h = full_evidence_hash(e)
    return h, os.path.join(base_dir, h + ".json"), os.path.join(base_dir, h + ".sha256")

def save_snapshot(e, base_dir="snapshots"):
    h, json_path, hash_path = _snapshot_paths(e, base_dir)
    os.makedirs(base_dir, exist_ok=True)
    payload = {"source": e.source, "domain": e.domain, "data": e.data, "timestamp": e.timestamp, "provenance": e.provenance}
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
    with open(json_path, "wb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    with open(hash_path, "w", encoding="utf-8") as f:
        f.write(hashlib.sha256(raw).hexdigest())
        f.flush()
        os.fsync(f.fileno())
    return {"status": "SAVED", "hash": h, "snapshot": json_path, "hash_file": hash_path}

def verify_snapshot(e, base_dir="snapshots"):
    h, json_path, hash_path = _snapshot_paths(e, base_dir)
    if not os.path.isfile(json_path) or not os.path.isfile(hash_path):
        return {"status": "MISSING", "hash": h, "snapshot": json_path}
    with open(json_path, "rb") as f:
        actual = hashlib.sha256(f.read()).hexdigest()
    with open(hash_path, "r", encoding="utf-8") as f:
        expected = f.read().strip()
    if actual == expected:
        return {"status": "VERIFIED", "hash": h, "snapshot": json_path}
    return {"status": "TAMPERED", "hash": h, "snapshot": json_path, "expected": expected, "actual": actual}
