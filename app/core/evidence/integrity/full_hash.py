import hashlib, json

def canonical_bytes(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")

def full_evidence_hash(record):
    payload = {"source": record.source, "domain": record.domain, "data": record.data, "timestamp": record.timestamp, "provenance": record.provenance}
    return hashlib.sha256(b"NEXRA-EVIDENCE-FULL-V1:" + canonical_bytes(payload)).hexdigest()
