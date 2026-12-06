import json

from app.core.evidence.ingest import ingest
from app.core.evidence.snapshot import save_snapshot


def test_save_snapshot_writes_canonical_evidence_and_hash_metadata(tmp_path):
    evidence = ingest(
        "trade_registry",
        "buyer",
        {"company": "Acme Imports", "country": "AE"},
        "2026-12-06T00:00:00Z",
        {"source_url": "https://example.com/buyer"},
    )

    result = save_snapshot(evidence, base_dir=str(tmp_path))

    snapshot_path = tmp_path / (result["hash"] + ".json")
    hash_path = tmp_path / (result["hash"] + ".sha256")
    assert result["status"] == "SAVED"
    assert result["snapshot"] == str(snapshot_path)
    assert result["hash_file"] == str(hash_path)
    assert snapshot_path.is_file()
    assert hash_path.is_file()

    payload = json.loads(snapshot_path.read_text(encoding="utf-8"))
    assert payload == {
        "source": "trade_registry",
        "domain": "buyer",
        "data": {"company": "Acme Imports", "country": "AE"},
        "timestamp": "2026-12-06T00:00:00Z",
        "provenance": {"source_url": "https://example.com/buyer"},
    }
    assert hash_path.read_text(encoding="utf-8") == result["hash"]


def test_save_snapshot_uses_evidence_content_for_snapshot_identity(tmp_path):
    first = ingest("registry", "buyer", {"name": "A"}, "2026-12-06")
    second = ingest("registry", "buyer", {"name": "B"}, "2026-12-06")

    first_result = save_snapshot(first, base_dir=str(tmp_path))
    second_result = save_snapshot(second, base_dir=str(tmp_path))

    assert first_result["hash"] != second_result["hash"]
    assert first_result["snapshot"] != second_result["snapshot"]
