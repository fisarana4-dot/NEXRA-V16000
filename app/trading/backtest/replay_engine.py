"""Replays an explicit trade list through MetricsCalculator. No default data."""
import hashlib
import json
from decimal import Decimal

from app.trading.backtest.metrics_calculator import MetricsCalculator, metrics_hash


def _text(value):
    s = format(Decimal(value), "f")
    return s.rstrip("0").rstrip(".") if "." in s else s


class ReplayBacktestEngine:
    def __init__(self, trades, calculator=None):
        self.trades = tuple(tuple(t) for t in trades)
        self.calculator = MetricsCalculator() if calculator is None else calculator

    def run(self):
        trades = self.trades
        metrics = self.calculator.calculate(trades)
        payload = json.dumps([[_text(i), _text(p)] for i, p in trades],
                             separators=(",", ":"))
        return {
            "status": "OK",
            "trade_count": len(trades),
            "metrics": metrics,
            "input_hash": hashlib.sha256(payload.encode()).hexdigest(),
            "metrics_hash": metrics_hash(metrics),
        }
