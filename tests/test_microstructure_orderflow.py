import pytest

from app.trading.gold.structure.bos_engine import bos_engine
from app.trading.gold.structure.choch_engine import choch_engine
from app.trading.gold.volume.rvol_engine import rvol_engine


@pytest.mark.parametrize(
    "volumes,expected",
    [
        ([10] * 20 + [20], "ABOVE_AVERAGE"),
        ([10] * 20 + [5], "BELOW_AVERAGE"),
        ([10] * 21, "AT_AVERAGE"),
    ],
)
def test_rvol_classifies_latest_volume_against_prior_twenty_bars(volumes, expected):
    assert rvol_engine.analyze(volumes)["status"] == expected


def test_rvol_requires_twenty_baseline_bars_and_one_current_bar():
    assert rvol_engine.analyze([10] * 20)["status"] == "INSUFFICIENT_DATA"


def test_rvol_reports_zero_baseline_without_dividing_by_zero():
    result = rvol_engine.analyze([0] * 20 + [10])
    assert result == {"rvol": None, "status": "ZERO_AVERAGE"}


def test_bos_only_signals_when_close_breaks_a_swing_boundary():
    assert bos_engine.detect({"close": 11, "swing_high": 10, "swing_low": 5}) == "BOS_UP"
    assert bos_engine.detect({"close": 4, "swing_high": 10, "swing_low": 5}) == "BOS_DOWN"
    assert bos_engine.detect({"close": 7, "swing_high": 10, "swing_low": 5}) == ""


def test_bos_does_not_signal_when_swing_boundaries_are_missing():
    assert bos_engine.detect({"close": 11, "swing_high": 10}) == ""


def test_choch_requires_break_against_the_current_trend():
    assert choch_engine.detect({
        "trend": "DOWN", "close": 11, "swing_high": 10, "swing_low": 5
    }) == "CHoCH_UP"
    assert choch_engine.detect({
        "trend": "UP", "close": 4, "swing_high": 10, "swing_low": 5
    }) == "CHoCH_DOWN"
    assert choch_engine.detect({
        "trend": "DOWN", "close": 4, "swing_high": 10, "swing_low": 5
    }) == ""
