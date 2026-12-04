"""P100 — prima por plazo ACM a 10 años sobre su mediana de 10 años -> VFITX, si no letra; contra VFITX siempre.

Criterio declarado antes de medir: docs/p100_prima_plazo_criterio.md (6fcc5d2).
Read-only: sin MT5, no toca la DB. Datos: .cache_p100/acm_tp10_monthly.csv (NY Fed), .cache_p100/VFITX.json (Yahoo),
.cache_p50/dtb3.json (FRED DTB3). El dato de fin del mes m decide el mes m+1.

  python tools/backtest_p100_prima_plazo.py              # dic-1991 -> dic-2008
  python tools/backtest_p100_prima_plazo.py --reserved   # ene-2009 -> nov-2026, solo si pasó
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
    out = os.path.join(ROOT, 'docs', 'p100_prima_plazo_resultado.json')
    guard(a.reserved, out)
    c = os.path.join(ROOT, '.cache_p100')
    tp = {r['m']: float(r['ACMTP10']) for r in csv.DictReader(open(os.path.join(c, 'acm_tp10_monthly.csv')))}
    tm = sorted(tp)

    def signal(dec_month, _ret):
        if dec_month not in tp:
            return None
        i = tm.index(dec_month)
        hist = [tp[x] for x in tm[max(0, i - 120):i]]
        if len(hist) < 60:
            return None
        return 1 if tp[dec_month] > float(np.median(hist)) else 0
    rows = monthly(os.path.join(c, 'VFITX.json'), signal)
    evaluate('P100 prima por plazo -> VFITX', rows, ('2009-01', '2026-11') if a.reserved else ('1991-12', '2008-12'),
             a.reserved, out, 'docs/p100_prima_plazo_criterio.md (6fcc5d2)', bench='VFITX')


if __name__ == '__main__':
    main()
