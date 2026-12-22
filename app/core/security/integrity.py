"""Canonical SHA-256 hash-chain helpers for tamper-evident records."""
import hashlib
import hmac
import json


def sha256(data: bytes) -> str:
    if not isinstance(data, bytes):
        raise TypeError("sha256 input must be bytes")
    return hashlib.sha256(data).hexdigest()


def chain_hash(payload, previous_hash=""):
    if not isinstance(previous_hash, str):
        raise TypeError("previous_hash must be a string")
    raw = json.dumps(
        payload, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    )
    return sha256((previous_hash + raw).encode("utf-8"))


def verify_chain(records):
    """Verify ordered {payload, hash} records; malformed input fails closed."""
    if not isinstance(records, (list, tuple)):
        return False
    previous = ""
    for record in records:
        if not isinstance(record, dict) or set(record) != {"payload", "hash"}:
            return False
        supplied = record["hash"]
        if (not isinstance(supplied, str) or len(supplied) != 64
                or any(char not in "0123456789abcdef" for char in supplied)):
            return False
        try:
            expected = chain_hash(record["payload"], previous)
        except (TypeError, ValueError, OverflowError):
            return False
        if not hmac.compare_digest(supplied, expected):
            return False
        previous = supplied
    return True
