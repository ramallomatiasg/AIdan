"""P95 — SLOOS (FRED DRTSCILM): endurecimiento sobre su mediana de 10 años -> letra, si no SPY; contra SPY siempre.

Criterio declarado antes de medir: docs/p95_sloos_sp500_criterio.md (dba2373).
Read-only: sin MT5, no toca la DB. Datos: .cache_p95/DRTSCILM.csv (FRED), .cache_p95/SPY.json (Yahoo),
.cache_p50/dtb3.json (FRED DTB3). Al cierre del mes m se usa la última observación con fecha <= 1ro del mes m-1.

  python tools/backtest_p95_sloos_sp500.py              # primer mes con 12 previos -> dic-2009
  python tools/backtest_p95_sloos_sp500.py --reserved   # ene-2010 -> oct-2026, solo si pasó
"""
import argparse
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, evaluate, guard, monthly  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p95_sloos_sp500_resultado.json')
    guard(a.reserved, out)
    obs = [(r['observation_date'][:7], float(r['DRTSCILM']))
           for r in csv.DictReader(open(os.path.join(ROOT, '.cache_p95', 'DRTSCILM.csv')))
           if r['DRTSCILM'] not in ('', '.')]

    def signal(dec_month, _ret):
        y, mo = int(dec_month[:4]), int(dec_month[5:7])
        lim = f'{y - (mo == 1)}-{12 if mo == 1 else mo - 1:02d}'
        idx = [i for i, (d, _) in enumerate(obs) if d <= lim]
        if not idx:
            return None
        i = idx[-1]
        hist = [v for _, v in obs[max(0, i - 40):i]]
        if len(hist) < 12:
            return None
        return 0 if obs[i][1] > float(np.median(hist)) else 1
    rows = monthly(os.path.join(ROOT, '.cache_p95', 'SPY.json'), signal)
    period = ('2010-01', '2026-10') if a.reserved else (min(rows), '2009-12')
    evaluate('P95 SLOOS -> SPY', rows, period, a.reserved, out, 'docs/p95_sloos_sp500_criterio.md (dba2373)',
             bench='SPY')


if __name__ == '__main__':
    main()
