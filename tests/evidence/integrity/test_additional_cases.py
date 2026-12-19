import pytest

from app.core.evidence.ingest import ingest
from app.core.evidence.integrity.full_hash import full_evidence_hash


def make_evidence(**changes):
    values = {
        "source": "trade_registry",
        "domain": "buyer",
        "data": {"company": "Acme Imports", "country": "AE"},
        "timestamp": "2026-12-06T00:00:00Z",
        "provenance": {"source_url": "https://example.com/buyer"},
    }
    values.update(changes)
    return ingest(
        values["source"], values["domain"], values["data"],
        values["timestamp"], values["provenance"]
    )


def test_full_hash_is_deterministic_for_unchanged_evidence():
    evidence = make_evidence()
    assert full_evidence_hash(evidence) == full_evidence_hash(evidence)


@pytest.mark.parametrize("field,value", [
    ("source", "second_registry"),
    ("domain", "supplier"),
    ("data", {"company": "Different Imports", "country": "AE"}),
    ("timestamp", "2026-12-07T00:00:00Z"),
    ("provenance", {"source_url": "https://other.example/buyer"}),
])
def test_full_hash_changes_when_any_evidence_field_changes(field, value):
    original = make_evidence()
    changed_values = {
        "source": original.source,
        "domain": original.domain,
        "data": original.data,
        "timestamp": original.timestamp,
        "provenance": original.provenance,
    }
    changed_values[field] = value
    changed = ingest(
        changed_values["source"], changed_values["domain"],
        changed_values["data"], changed_values["timestamp"],
        changed_values["provenance"]
    )
    assert full_evidence_hash(original) != full_evidence_hash(changed)


def test_full_hash_rejects_non_finite_numbers():
    evidence = make_evidence(data={"score": float("nan")})
    with pytest.raises(ValueError):
        full_evidence_hash(evidence)
