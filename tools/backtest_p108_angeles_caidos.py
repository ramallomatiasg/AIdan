"""P108 — ANGL (ángeles caídos) menos HYG, mensual.

Criterio declarado antes de medir: docs/p108_angeles_caidos_criterio.md (84eefaf).
Read-only: sin MT5, no toca la DB. Datos: .cache_p108/ (Yahoo adjclose).

  python tools/backtest_p108_angeles_caidos.py              # mayo-2012 -> dic-2018
  python tools/backtest_p108_angeles_caidos.py --reserved   # ene-2019 -> nov-2026, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

COST, PESS, BOOT, SEED, BLK = 0.0010, 0.0020, 5000, 20261207, 6


def monthly(t):
    px = json.load(open(os.path.join(ROOT, '.cache_p108', f'{t}.json')))
    me = {}
    for k in sorted(px):
        me[k[:7]] = px[k]
    return me


def bootci(x, rng):
    n = len(x)
    nb, stt = int(np.ceil(n / BLK)), np.arange(0, n - BLK + 1)
    bs = np.sort([x[np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]].mean()
                  for _ in range(BOOT)])
    return float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p108_angeles_caidos_resultado.json')
    guard(a.reserved, out)
    d = {t: monthly(t) for t in ('ANGL', 'HYG', 'IEF', 'SPY')}
    ms = sorted(set(d['ANGL']) & set(d['HYG']) & set(d['IEF']) & set(d['SPY']))
    ret = {t: {ms[i]: d[t][ms[i]] / d[t][ms[i - 1]] - 1 for i in range(1, len(ms))} for t in d}
    per = ('2019-01', '2026-11') if a.reserved else ('2012-05', '2018-12')
    used = [m for m in ms[1:] if per[0] <= m <= per[1]]
    g = np.array([ret['ANGL'][m] - ret['HYG'][m] for m in used])
    n = len(g)
    net, pes = g - COST, g - PESS
    h = n // 2
    rng = np.random.default_rng(SEED)
    ci = bootci(net, rng)
    X = np.column_stack([np.ones(n), [ret['SPY'][m] for m in used], [ret['IEF'][m] for m in used]])
    beta = np.linalg.lstsq(X, g, rcond=None)[0]
    alpha_net = beta[0] - COST
    resid = g - X @ beta
    ci_a = bootci(resid + alpha_net, rng)
    sh = lambda x: float(x.mean() / x.std(ddof=1) * np.sqrt(12))
    ang = np.array([ret['ANGL'][m] for m in used])
    hyg = np.array([ret['HYG'][m] for m in used])
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P108 {tag}: {n} meses ({used[0]} -> {used[-1]})')
    print(f'  bruta {g.mean():+.3%}/mes  neta {net.mean():+.3%}  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades '
          f'{net[:h].mean():+.3%} / {net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}  positivos {(net > 0).mean():.0%}')
    print(f'  alfa (sobre SPY, IEF) neto {alpha_net:+.3%}/mes  CI95 [{ci_a[0]:+.3%}, {ci_a[1]:+.3%}]  '
          f'beta SPY {beta[1]:+.3f}  beta IEF {beta[2]:+.3f}')
    print(f'  descriptivo: Sharpe ANGL {sh(ang):.2f}  HYG {sh(hyg):.2f}  diferencial {sh(g):.2f}')
    if a.reserved:
        crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
                '5_alfa_neto>0_CI>0': alpha_net > 0 and ci_a[0] > 0}
    else:
        crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
                '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0,
                '5_alfa_neto>0_CI>0': alpha_net > 0 and ci_a[0] > 0}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P108 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=[used[0], used[-1]], bruta=float(g.mean()), neta=float(net.mean()), ci=list(ci),
                   mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()),
                   alfa_neto=float(alpha_net), ci_alfa=list(ci_a), beta_spy=float(beta[1]), beta_ief=float(beta[2]),
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p108_angeles_caidos_criterio.md (84eefaf)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
