import hashlib
import json
def canonical_bytes(data):
    return json.dumps(
        data,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")
def evidence_hash(data):
    return hashlib.sha256(b"NEXRA-EVIDENCE-V1:" + canonical_bytes(data)).hexdigest()
