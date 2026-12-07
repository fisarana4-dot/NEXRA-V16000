from types import SimpleNamespace as NS
from app.core.evidence.snapshot import save_snapshot, verify_snapshot
def _e(): return NS(source="s", domain="d", data={"a": 1}, timestamp="t", provenance={})
def test_save_then_verify(tmp_path):
    assert save_snapshot(_e(), str(tmp_path))["status"] == "SAVED"
    assert verify_snapshot(_e(), str(tmp_path))["status"] == "VERIFIED"
