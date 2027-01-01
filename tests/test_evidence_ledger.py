from app.trading.backtest.evidence_ledger import EvidenceLedger
def test_seal():
    assert EvidenceLedger().seal({"k":"v"}) is not None
