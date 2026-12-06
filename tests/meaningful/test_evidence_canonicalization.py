import hashlib
import json

import pytest

from app.core.evidence.security.canonical import canonical_bytes, evidence_hash


def test_canonical_bytes_sort_mapping_keys():
    assert canonical_bytes({"b": 2, "a": 1}) == b'{"a":1,"b":2}'


def test_canonical_bytes_uses_compact_json():
    assert canonical_bytes({"name": "Acme", "active": True}) == b'{"active":true,"name":"Acme"}'


def test_canonical_bytes_preserves_unicode_without_ascii_escaping():
    assert "کراچی".encode("utf-8") in canonical_bytes({"city": "کراچی"})


def test_canonical_bytes_rejects_nan():
    with pytest.raises(ValueError):
        canonical_bytes({"score": float("nan")})


def test_canonical_bytes_rejects_infinity():
    with pytest.raises(ValueError):
        canonical_bytes({"score": float("inf")})


def test_hash_is_independent_of_mapping_insertion_order():
    assert evidence_hash({"a": 1, "b": 2}) == evidence_hash({"b": 2, "a": 1})


def test_hash_changes_when_evidence_changes():
    assert evidence_hash({"buyer": "A"}) != evidence_hash({"buyer": "B"})


def test_hash_uses_nexra_versioned_domain_prefix():
    payload = {"id": 7}
    expected = hashlib.sha256(b"NEXRA-EVIDENCE-V1:" + canonical_bytes(payload)).hexdigest()
    assert evidence_hash(payload) == expected
