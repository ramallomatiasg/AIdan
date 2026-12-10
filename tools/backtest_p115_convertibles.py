"""P115 — CWB cubierto con SPY e IEF (betas de descubrimiento congelados), mensual en exceso de la letra.

Criterio declarado antes de medir: docs/p115_convertibles_cwb_criterio.md (990dfb6).
Read-only: sin MT5, no toca la DB. Datos: .cache_p115/ (Yahoo adjclose), .cache_p50/dtb3.json (FRED DTB3).

  python tools/backtest_p115_convertibles.py              # may-2009 -> dic-2017
  python tools/backtest_p115_convertibles.py --reserved   # ene-2018 -> nov-2026, solo si pasó
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p89_sentimiento_michigan import step  # noqa: E402
from backtest_p108_angeles_caidos import bootci  # noqa: E402

C = os.path.join(ROOT, '.cache_p115')
COST, PESS, SEED = 0.0005, 0.0010, 20261209
DISC = ('2009-05', '2017-12')


def excess():
    px = {t: json.load(open(os.path.join(C, f'{t}.json'))) for t in ('CWB', 'SPY', 'IEF')}
    tb = step(os.path.join(ROOT, '.cache_p50', 'dtb3.json'), 0.01)
    cal = sorted(set(px['CWB']) & set(px['SPY']) & set(px['IEF']))
    me = {}
    for k in cal:
        me[k[:7]] = k
    ms = sorted(me)
    out = {}
    for a, b in zip(ms[:-1], ms[1:]):
        rf = tb(dt.date.fromisoformat(me[a])) / 12
        out[b] = [px[t][me[b]] / px[t][me[a]] - 1 - rf for t in ('CWB', 'SPY', 'IEF')]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p115_convertibles_resultado.json')
    guard(a.reserved, out)
    ex = excess()
    dm = [m for m in sorted(ex) if DISC[0] <= m <= DISC[1]]
    Xd = np.column_stack([np.ones(len(dm)), [ex[m][1] for m in dm], [ex[m][2] for m in dm]])
    beta = np.linalg.lstsq(Xd, np.array([ex[m][0] for m in dm]), rcond=None)[0]
    per = ('2018-01', '2026-11') if a.reserved else DISC
    used = [m for m in sorted(ex) if per[0] <= m <= per[1]]
    hedged = np.array([ex[m][0] - beta[1] * ex[m][1] - beta[2] * ex[m][2] for m in used])
    net, pes = hedged - COST, hedged - PESS
    n, h = len(used), len(used) // 2
    ci = bootci(net, np.random.default_rng(SEED))
    cwb = np.array([ex[m][0] for m in used]); spy = np.array([ex[m][1] for m in used])
    mix = np.array([.6 * ex[m][1] + .4 * ex[m][2] for m in used])
    sh = lambda x: float(x.mean() / x.std(ddof=1) * np.sqrt(12))
    eq = np.cumprod(1 + cwb)
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P115 {tag}: {n} meses ({used[0]} -> {used[-1]}); betas (descubrimiento) SPY {beta[1]:+.3f} IEF {beta[2]:+.3f}')
    print(f'  alfa neto {net.mean():+.3%}/mes  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {net[:h].mean():+.3%} / '
          f'{net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    print(f'  descriptivo: Sharpe CWB {sh(cwb):.2f}  SPY {sh(spy):.2f}  60/40 {sh(mix):.2f}  cubierto {sh(net):.2f}  '
          f'caída máx CWB {float((eq / np.maximum.accumulate(eq) - 1).min()):+.1%}')
    crit = {'1_alfa_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
            '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '12'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P115 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=[used[0], used[-1]], beta_spy=float(beta[1]), beta_ief=float(beta[2]),
                   alfa_neto=float(net.mean()), ci=list(ci), mitades=[float(net[:h].mean()), float(net[h:].mean())],
                   pesimista=float(pes.mean()), sharpe_cwb=sh(cwb), sharpe_spy=sh(spy), sharpe_6040=sh(mix),
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p115_convertibles_cwb_criterio.md (990dfb6)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
