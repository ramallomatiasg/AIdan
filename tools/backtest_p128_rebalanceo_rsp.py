"""P128 — adelantarse al rebalanceo trimestral del S&P 500 de peso igual (3er viernes de mar/jun/sep/dic).

Criterio declarado antes de medir: docs/p128_rebalanceo_rsp_criterio.md (df36f34).
Read-only: sin MT5, no toca la DB. Datos: .cache_p113/ (Yahoo adjclose, composición actual).

  python tools/backtest_p128_rebalanceo_rsp.py              # descubrimiento 2008-2016
  python tools/backtest_p128_rebalanceo_rsp.py --reserved   # reserva 2017-2026, solo si pasó
"""
import argparse
import bisect
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

C = os.path.join(ROOT, '.cache_p113')
COST, PESS, SHIFT, BOOT, SEED = 0.0040, 0.0060, 15, 5000, 20261223


def load():
    tk = open(os.path.join(C, 'tickers.txt')).read().split()
    spy = json.load(open(os.path.join(C, 'SPY.json')))
    cal = sorted(spy)
    ix = {d: i for i, d in enumerate(cal)}
    P = np.full((len(cal), len(tk)), np.nan)
    for j, s in enumerate(tk):
        f = os.path.join(C, f"{s.replace('.', '-')}.json")
        if os.path.exists(f):
            for d, v in json.load(open(f)).items():
                if d in ix and v:
                    P[ix[d], j] = v
    return cal, P, np.array([spy[d] for d in cal])


def rebal_idx(cal, y0, y1):
    out = []
    for y in range(y0, y1 + 1):
        for m in (3, 6, 9, 12):
            d = dt.date(y, m, 1)
            d += dt.timedelta(days=(4 - d.weekday()) % 7 + 14)
            i = bisect.bisect_right(cal, d.isoformat()) - 1
            if d.isoformat() <= cal[-1]:
                out.append(i)
    return out


def leg(P, spy, prev, x):
    """señal prev -> x-5, retorno x-5 -> x. Devuelve (bruto, perdedoras, ganadoras, spy, conjuntos)."""
    e = x - 5
    ok = ~np.isnan(P[prev]) & ~np.isnan(P[e]) & ~np.isnan(P[x])
    j = np.nonzero(ok)[0]
    if len(j) < 100:
        return None
    o = j[np.argsort(P[e, j] / P[prev, j], kind='stable')]
    k = len(o) // 5
    L, S = o[:k], o[-k:]
    r = lambda g, a, b: float(np.mean(P[b, g] / P[a, g] - 1))
    return dict(g=r(L, e, x) - r(S, e, x), L=r(L, e, x), S=r(S, e, x), spy=spy[x] / spy[e] - 1, n=len(j), sets=(L, S))


def ci(x, rng):
    m = x[rng.integers(0, len(x), (BOOT, len(x)))].mean(1)
    return [float(q) for q in np.percentile(m, [2.5, 97.5])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p128_rebalanceo_rsp_resultado.json')
    guard(a.reserved, out)
    cal, P, spy = load()
    y0, y1 = (2017, 2026) if a.reserved else (2008, 2016)
    R = rebal_idx(cal, y0 - 1, y1)
    R = [i for i in R if cal[i][:7] >= f'{y0 - 1}-12']
    rows = []
    for prev, x in zip(R[:-1], R[1:]):
        m = leg(P, spy, prev, x)
        c1, c2 = leg(P, spy, prev, x - SHIFT), leg(P, spy, prev, x + SHIFT)
        L, S = m['sets']
        post = np.nanmean(P[x + 5, L] / P[x, L] - 1) - np.nanmean(P[x + 5, S] / P[x, S] - 1)
        rows.append((m['g'], (c1['g'] + c2['g']) / 2, m['L'] - m['spy'], m['S'] - m['spy'], post, m['n'], c1['g'], c2['g']))
    z = np.array(rows)
    g, ctl = z[:, 0], z[:, 1]
    net, d = g - COST, g - ctl
    rng = np.random.default_rng(SEED)
    cn, cd = ci(net, rng), ci(d, rng)
    n, h = len(g), len(g) // 2
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P128 {tag}: {n} trimestres ({cal[R[1]]} -> {cal[R[-1]]}), acciones {int(z[:, 5].min())}-{int(z[:, 5].max())}')
    print(f'  bruto {g.mean():+.3%}/trimestre  neto {net.mean():+.3%}  CI95 [{cn[0]:+.3%}, {cn[1]:+.3%}]  mitades '
          f'{net[:h].mean():+.3%} / {net[h:].mean():+.3%}  pesimista {(g - PESS).mean():+.3%}  ganados {(net > 0).sum()}/{n}')
    print(f'  control {ctl.mean():+.3%} (antes {z[:, 6].mean():+.3%}, después {z[:, 7].mean():+.3%})  diferencia '
          f'{d.mean():+.3%}  CI95 [{cd[0]:+.3%}, {cd[1]:+.3%}]')
    print(f'  descriptivo: perdedoras - SPY {z[:, 2].mean():+.3%} · ganadoras - SPY {z[:, 3].mean():+.3%} · '
          f'5 ruedas después de R {z[:, 4].mean():+.3%}')
    crit = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': cn[0] > 0, '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0,
            '4_pesimista>0': (g - PESS).mean() > 0, '5_dif_control_CI_inf>0': cd[0] > 0}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '125'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P128 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(trimestres=n, bruto=float(g.mean()), neto=float(net.mean()), ci=cn,
                   mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float((g - PESS).mean()),
                   control=float(ctl.mean()), diferencia=float(d.mean()), ci_dif=cd,
                   perdedoras_spy=float(z[:, 2].mean()), ganadoras_spy=float(z[:, 3].mean()), post5=float(z[:, 4].mean()),
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p128_rebalanceo_rsp_criterio.md (df36f34)'), open(path, 'w'), indent=1)


if __name__ == '__main__':
    main()
