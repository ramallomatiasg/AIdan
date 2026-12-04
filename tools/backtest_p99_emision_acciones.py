"""P99 — emisión neta de acciones (Fed Z.1): sobre su mediana de 10 años -> letra, si no VFINX; contra VFINX siempre.

Criterio declarado antes de medir: docs/p99_emision_acciones_criterio.md (3b9e71b).
Read-only: sin MT5, no toca la DB. Datos: .cache_p99/BOGZ1FU103164103Q.json, .cache_p99/NCBEILQ027S.json (FRED),
.cache_p99/VFINX.json (Yahoo), .cache_p50/dtb3.json. Un trimestre que termina en el mes e se usa al cierre de e+3.

  python tools/backtest_p99_emision_acciones.py              # ene-1981 -> dic-2002
  python tools/backtest_p99_emision_acciones.py --reserved   # ene-2003 -> nov-2026, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, evaluate, guard, monthly  # noqa: E402
from backtest_p98_deuda_margen import back  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p99_emision_acciones_resultado.json')
    guard(a.reserved, out)
    c = os.path.join(ROOT, '.cache_p99')
    fl = {k[:7]: v for k, v in json.load(open(os.path.join(c, 'BOGZ1FU103164103Q.json'))).items()}
    lv = {k[:7]: v for k, v in json.load(open(os.path.join(c, 'NCBEILQ027S.json'))).items()}
    qs = sorted(set(fl) & set(lv))  # fecha FRED = 1er mes del trimestre
    I = {}
    for i in range(3, len(qs)):
        last4 = qs[i - 3:i + 1]
        if back(qs[i], 9) == qs[i - 3] and lv[qs[i]] > 0:
            I[qs[i]] = sum(fl[q] for q in last4) / lv[qs[i]]
    iq = sorted(I)

    def signal(dec_month, _ret):
        # trimestre que arranca en q termina en q+2 y se usa al cierre de q+5
        av = [q for q in iq if q <= back(dec_month, 5)]
        if not av:
            return None
        k = iq.index(av[-1])
        hist = [I[x] for x in iq[max(0, k - 40):k]]
        if len(hist) < 20:
            return None
        return 0 if I[av[-1]] > float(np.median(hist)) else 1
    rows = monthly(os.path.join(c, 'VFINX.json'), signal)
    evaluate('P99 emision neta -> VFINX', rows, ('2003-01', '2026-11') if a.reserved else ('1981-01', '2002-12'),
             a.reserved, out, 'docs/p99_emision_acciones_criterio.md (3b9e71b)')


if __name__ == '__main__':
    main()
