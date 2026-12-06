import pytest

from app.core.evidence.contract import Evidence
from app.core.evidence.ingest import ingest
from app.core.evidence.validator import validate


def test_ingest_preserves_all_evidence_fields():
    provenance = {"source_url": "https://example.com/item"}
    evidence = ingest("registry", "buyer", {"name": "Acme"}, "2026-12-06", provenance)
    assert isinstance(evidence, Evidence)
    assert evidence.source == "registry"
    assert evidence.domain == "buyer"
    assert evidence.data == {"name": "Acme"}
    assert evidence.timestamp == "2026-12-06"
    assert evidence.provenance is provenance


def test_ingest_defaults_provenance_to_none():
    evidence = ingest("registry", "buyer", {"name": "Acme"}, "2026-12-06")
    assert evidence.provenance is None


def test_validator_accepts_complete_evidence():
    evidence = Evidence("registry", "buyer", {"name": "Acme"}, "2026-12-06")
    assert validate(evidence) is True


@pytest.mark.parametrize(
    "field,value",
    [
        ("source", ""),
        ("domain", ""),
        ("timestamp", ""),
        ("data", []),
        ("data", None),
    ],
)
def test_validator_rejects_missing_or_wrongly_typed_required_fields(field, value):
    values = {
        "source": "registry",
        "domain": "buyer",
        "data": {"name": "Acme"},
        "timestamp": "2026-12-06",
    }
    values[field] = value
    assert validate(Evidence(**values)) is False


def test_validator_accepts_empty_data_mapping():
    evidence = Evidence("registry", "buyer", {}, "2026-12-06")
    assert validate(evidence) is True
