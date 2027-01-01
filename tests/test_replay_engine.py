from decimal import Decimal as D

import pytest

from app.trading.backtest.replay_engine import ReplayBacktestEngine

TRADES = [("1000", "100"), ("1000", "-50"), ("1000", "200"), ("1000", "-100")]


def test_end_to_end_golden():
    r = ReplayBacktestEngine(TRADES).run()
    assert r["trade_count"] == 4
    assert r["metrics"]["net_profit"] == D("150")
    assert r["metrics"]["max_drawdown"] == D("100")
    assert r["input_hash"] == "aa4b09ea0a820dbeb051c72af81744e6eced68e9b86c67e4bf0a568ca1c8c20b"
    assert r["metrics_hash"] == "07028a466dbdc4677e26e3a7b869b9a8198852f44eb0335787d971ae54103f57"


def test_input_order_changes_input_hash():
    a = ReplayBacktestEngine(TRADES).run()
    b = ReplayBacktestEngine(TRADES[::-1]).run()
    assert a["input_hash"] != b["input_hash"]


def test_no_trades_argument_fails():
    with pytest.raises(TypeError):
        ReplayBacktestEngine()


def test_empty_trades_fails():
    with pytest.raises(ValueError):
        ReplayBacktestEngine([]).run()
