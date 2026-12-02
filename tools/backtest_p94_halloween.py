"""P94 — Efecto Halloween: VFINX nov-abr, letra may-oct; contra VFINX siempre.

Criterio declarado antes de medir: docs/p94_halloween_criterio.md (5847150).
Read-only: sin MT5, no toca la DB. Datos: .cache_p94/VFINX.json (Yahoo), .cache_p50/dtb3.json (FRED DTB3).
Control al azar: cada año, ventana de 6 meses consecutivos dentro con arranque al azar.

  python tools/backtest_p94_halloween.py              # ene-1981 -> dic-2002
  python tools/backtest_p94_halloween.py --reserved   # ene-2003 -> oct-2026, solo si pasó
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, evaluate, guard, monthly  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p94_halloween_resultado.json')
    guard(a.reserved, out)
    rows = monthly(os.path.join(ROOT, '.cache_p94', 'VFINX.json'),
                   lambda _dec, ret: 1 if int(ret[5:7]) in (11, 12, 1, 2, 3, 4) else 0)
    period = ('2003-01', '2026-10') if a.reserved else ('1981-01', '2002-12')
    ms = [m for m in sorted(rows) if period[0] <= m <= period[1]]
    years = sorted({m[:4] for m in ms})
    mon = np.array([int(m[5:7]) - 1 for m in ms])
    yi = np.array([years.index(m[:4]) for m in ms])

    def rand_inside(g):
        start = g.integers(0, 12, len(years))[yi]
        return (((mon - start) % 12) < 6).astype(float)
    evaluate('P94 Halloween -> VFINX', rows, period, a.reserved, out, 'docs/p94_halloween_criterio.md (5847150)',
             rand_inside=rand_inside)


if __name__ == '__main__':
    main()
