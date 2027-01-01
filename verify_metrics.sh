#!/usr/bin/env bash
# Run from the repo root: bash verify_metrics.sh
F=app/trading/backtest/metrics_calculator.py
T=tests/test_metrics_golden.py
run() { PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider "$T"; }
{
  date -u; git rev-parse HEAD; sha256sum "$F" "$T"
  run; ok=$?; echo "normal_exit=$ok"
  cp "$F" "$F.bak"
  trap 'mv -f "$F.bak" "$F" 2>/dev/null' EXIT
  sed -i 's/net \* 100 \/ investment/net * 10 \/ investment/' "$F"
  if cmp -s "$F" "$F.bak"; then bad=99; else run; bad=$?; fi
  mv -f "$F.bak" "$F"
  echo "mutant_exit=$bad"; sha256sum "$F"
  if [ "$ok" -eq 0 ] && [ "$bad" -eq 1 ]; then echo VERDICT=PASS; else echo VERDICT=FAIL; fi
} 2>&1 | tee metrics_evidence.log
grep -qx 'VERDICT=PASS' metrics_evidence.log
