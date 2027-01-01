from decimal import Decimal as D

import pytest

from app.trading.backtest.metrics_calculator import MetricsCalculator, metrics_hash

TRADES = [("1000", "100"), ("1000", "-50"), ("1000", "200"), ("1000", "-100")]
EXPECTED = {
    "total_investment": D("4000"), "total_revenue": D("4150"),
    "net_profit": D("150"), "roi_pct": D("3.75"), "win_rate_pct": D("50"),
    "average_profit": D("150"), "average_loss": D("75"),
    "risk_reward": D("2"), "max_drawdown": D("100"),
}
GOLDEN_SHA256 = "07028a466dbdc4677e26e3a7b869b9a8198852f44eb0335787d971ae54103f57"


def test_golden_values_and_hash():
    result = MetricsCalculator().calculate(TRADES)
    assert result == EXPECTED
    assert metrics_hash(result) == GOLDEN_SHA256


def test_no_losses_has_no_ratio():
    result = MetricsCalculator().calculate([("10", "1")])
    assert result["average_loss"] is None
    assert result["risk_reward"] is None


@pytest.mark.parametrize("trades, error", [
    ([], ValueError),
    ([(1000, 1.5)], TypeError),
    ([(0, 1)], ValueError),
    ([(1000, "NaN")], ValueError),
])
def test_bad_input_fails_closed(trades, error):
    with pytest.raises(error):
        MetricsCalculator().calculate(trades)
