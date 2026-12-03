"""P96 — tasa real (FRED DFII10) bajó en 3 meses -> GLD, si no letra; contra GLD siempre.

Criterio declarado antes de medir: docs/p96_oro_tasa_real_criterio.md (53be0af).
Read-only: sin MT5, no toca la DB. Datos: .cache_p96/GLD.json (Yahoo), .cache_p96/DFII10.json (FRED),
.cache_p50/dtb3.json (FRED DTB3). Al cierre del mes m se usa el último DFII10 del mes m contra el del mes m-3.

  python tools/backtest_p96_oro_tasa_real.py              # dic-2004 -> dic-2014
  python tools/backtest_p96_oro_tasa_real.py --reserved   # ene-2015 -> nov-2026, solo si pasó
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, evaluate, guard, monthly  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p96_oro_tasa_real_resultado.json')
    guard(a.reserved, out)
    tips = json.load(open(os.path.join(ROOT, '.cache_p96', 'DFII10.json')))
    last = {}
    for d in sorted(tips):
        last[d[:7]] = tips[d]

    def back(m, k):
        y, mo = int(m[:4]), int(m[5:7]) - k
        while mo < 1:
            mo += 12
            y -= 1
        return f'{y}-{mo:02d}'

    def signal(dec_month, _ret):
        r0, r3 = last.get(dec_month), last.get(back(dec_month, 3))
        if r0 is None or r3 is None:
            return None
        return 1 if r0 < r3 else 0
    rows = monthly(os.path.join(ROOT, '.cache_p96', 'GLD.json'), signal)
    period = ('2015-01', '2026-11') if a.reserved else ('2004-12', '2014-12')
    evaluate('P96 tasa real -> GLD', rows, period, a.reserved, out, 'docs/p96_oro_tasa_real_criterio.md (53be0af)',
             bench='GLD')


if __name__ == '__main__':
    main()
