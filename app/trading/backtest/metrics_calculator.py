"""Deterministic trade metrics. Money is Decimal, int or str; float is rejected."""
import hashlib
import json
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext


def _dec(value):
    if isinstance(value, bool) or not isinstance(value, (Decimal, int, str)):
        raise TypeError(f"use Decimal, int or str, not {type(value).__name__}")
    number = Decimal(value)
    if not number.is_finite():
        raise ValueError("value must be finite")
    return number


class MetricsCalculator:
    def calculate(self, trades):
        """trades: ordered list of (investment, pnl). Ratios are None if undefined."""
        with localcontext(Context(prec=28, rounding=ROUND_HALF_EVEN)):
            rows = [(_dec(i), _dec(p)) for i, p in trades]
            if not rows:
                raise ValueError("no trades")
            if any(i <= 0 for i, _ in rows):
                raise ValueError("investment must be positive")
            pnls = [p for _, p in rows]
            wins = [p for p in pnls if p > 0]
            losses = [-p for p in pnls if p < 0]
            investment = sum(i for i, _ in rows)
            net = sum(pnls)
            avg_win = sum(wins) / len(wins) if wins else None
            avg_loss = sum(losses) / len(losses) if losses else None
            equity = peak = drawdown = Decimal(0)
            for pnl in pnls:
                equity += pnl
                peak = max(peak, equity)
                drawdown = max(drawdown, peak - equity)
            return {
                "total_investment": investment,
                "total_revenue": investment + net,
                "net_profit": net,
                "roi_pct": net * 100 / investment,
                "win_rate_pct": Decimal(len(wins)) * 100 / len(pnls),
                "average_profit": avg_win,
                "average_loss": avg_loss,
                "risk_reward": avg_win / avg_loss if wins and losses else None,
                "max_drawdown": drawdown,
            }


def metrics_hash(metrics):
    """SHA-256 of canonical JSON; 150 and 150.00 hash the same."""
    def text(v):
        if v is None:
            return None
        s = format(v, "f")
        return s.rstrip("0").rstrip(".") if "." in s else s
    payload = json.dumps({k: text(v) for k, v in metrics.items()},
                         sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()
