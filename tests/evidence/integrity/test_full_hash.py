from app.core.evidence.ingest import ingest
from app.core.evidence.integrity.full_hash import full_evidence_hash

def test_full_hash_covers_all_fields():
    e = ingest("TEST_SOURCE", "TEST_DOMAIN", {"value": 1}, "2026-11-28T00:00:00Z", {"url": "https://example.com"})
    h1 = full_evidence_hash(e)
    assert len(h1) == 64
    e.provenance = {"url": "https://changed.example.com"}
    h2 = full_evidence_hash(e)
    assert h1 != h2
