"""P98 — deuda de margen FINRA: crecimiento anual sobre su p80 de 10 años -> letra, si no SPY; contra SPY siempre.

Criterio declarado antes de medir: docs/p98_deuda_margen_criterio.md (2ae3835).
Read-only: sin MT5, no toca la DB. Datos: .cache_p98/margin-statistics.xlsx (FINRA), .cache_p98/SPY.json (Yahoo),
.cache_p50/dtb3.json (FRED DTB3). Al cierre del mes m se usa el dato del mes m-2.

  python tools/backtest_p98_deuda_margen.py              # primer mes con 36 G previos -> dic-2011
  python tools/backtest_p98_deuda_margen.py --reserved   # ene-2012 -> nov-2026, solo si pasó
"""
import argparse
import os
import sys

import numpy as np
import openpyxl

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, evaluate, guard, monthly  # noqa: E402


def back(m, k):
    y, mo = int(m[:4]), int(m[5:7]) - k
    while mo < 1:
        mo += 12
        y -= 1
    return f'{y}-{mo:02d}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p98_deuda_margen_resultado.json')
    guard(a.reserved, out)
    ws = openpyxl.load_workbook(os.path.join(ROOT, '.cache_p98', 'margin-statistics.xlsx'), read_only=True)[
        'Customer Margin Balances']
    debt = {str(r[0])[:7]: float(r[1]) for r in list(ws.iter_rows(values_only=True))[1:] if r[0] and r[1]}
    G = {m: debt[m] / debt[back(m, 12)] - 1 for m in debt if back(m, 12) in debt}
    gm = sorted(G)

    def signal(dec_month, _ret):
        ref = back(dec_month, 2)
        if ref not in G:
            return None
        i = gm.index(ref)
        hist = [G[x] for x in gm[max(0, i - 120):i]]
        if len(hist) < 36:
            return None
        return 0 if G[ref] > float(np.percentile(hist, 80)) else 1
    rows = monthly(os.path.join(ROOT, '.cache_p98', 'SPY.json'), signal)
    period = ('2012-01', '2026-11') if a.reserved else (min(rows), '2011-12')
    evaluate('P98 deuda de margen -> SPY', rows, period, a.reserved, out, 'docs/p98_deuda_margen_criterio.md (2ae3835)',
             bench='SPY')


if __name__ == '__main__':
    main()
