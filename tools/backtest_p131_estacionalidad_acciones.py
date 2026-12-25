"""P131 — estacionalidad entre acciones del S&P 500 (mismo mes calendario de los 10 años previos).

Criterio declarado antes de medir: docs/p131_estacionalidad_acciones_criterio.md (4563eac).
Read-only: sin MT5, no toca la DB. Datos: .cache_p113/ (Yahoo adjclose, composición actual).

  python tools/backtest_p131_estacionalidad_acciones.py [--selftest | --reserved]
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p128_rebalanceo_rsp import load  # noqa: E402

COST, PESS, BOOT, BLK, SEED, REPS = 0.0010, 0.0020, 5000, 6, 20261225, 1000


def month_returns(cal, P):
    """Retorno entre últimas ruedas de cada mes; el último mes solo cuenta si terminó."""
    last = [i for i in range(len(cal) - 1) if cal[i][:7] != cal[i + 1][:7]]
    return [cal[i][:7] for i in last[1:]], P[last[1:]] / P[last[:-1]] - 1


def signal(R, t, k):
    lags = [12 * a - k for a in range(1, 11) if t - (12 * a - k) >= 0]
    X = R[[t - g for g in lags]]
    n = (~np.isnan(X)).sum(0)
    s = np.where(n >= 5, np.nansum(X, 0) / np.maximum(n, 1), np.nan)
    return s


def run(R, t0, t1, k):
    """k=0: la regla; k=1..11: mes equivocado. Devuelve bruto, rotación, larga - universo, n."""
    g, rot, lu, ns = [], [], [], []
    w0 = np.zeros(R.shape[1])
    for t in range(t0, t1):
        s = signal(R, t, k)
        j = np.nonzero(~np.isnan(s) & ~np.isnan(R[t]))[0]
        if len(j) < 100:
            raise SystemExit(f'menos de 100 acciones en t={t}')
        o = j[np.argsort(s[j], kind='stable')]
        q = len(o) // 10
        w = np.zeros(R.shape[1])
        w[o[-q:]], w[o[:q]] = 1 / q, -1 / q
        g.append(float(np.nansum(w * np.nan_to_num(R[t]))))
        rot.append(float(np.abs(w - w0).sum()))
        lu.append(float(R[t, o[-q:]].mean() - R[t, j].mean()))
        ns.append(len(j))
        w0 = w
    return np.array(g), np.array(rot), np.array(lu), ns


def evaluate(R, t0, t1, reserved, tag):
    res = {k: run(R, t0, t1, k) for k in range(12)}
    g, rot, lu, ns = res[0]
    n, h = len(g), len(g) // 2
    net, pes = g - rot * COST, g - rot * PESS
    rng = np.random.default_rng(SEED)
    nb = -(-n // BLK)
    ix = (rng.integers(0, n - BLK + 1, (BOOT, nb))[:, :, None] + np.arange(BLK)).reshape(BOOT, -1)[:, :n]
    ci = [float(q) for q in np.percentile(net[ix].mean(1), [2.5, 97.5])]
    W = np.array([res[k][0] for k in range(1, 12)])
    ctl = W[rng.integers(0, 11, (REPS, n)), np.arange(n)].mean(1)
    p95 = float(np.percentile(ctl, 95))
    print(f'== P131 {tag}: {n} meses, acciones {min(ns)}-{max(ns)}, rotación media {rot.mean():.2f} ({rot.mean() * COST:.2%}/mes)')
    print(f'  bruto {g.mean():+.3%}/mes  neto {net.mean():+.3%}  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {net[:h].mean():+.3%} / '
          f'{net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    print(f'  control (mes equivocado) media {ctl.mean():+.3%} p95 {p95:+.3%} · por k: ' + ' '.join(f'{x:+.2%}' for x in W.mean(1)))
    print(f'  descriptivo: pata larga - universo {lu.mean():+.3%}/mes bruto · peor mes {net.min():+.1%}')
    crit = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0,
            '4_pesimista>0': pes.mean() > 0, '5_bruto>p95': g.mean() > p95}
    if reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '125'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P131 {tag}: {"PASA" if ok else "NO PASA"}')
    return dict(meses=n, bruto=float(g.mean()), neto=float(net.mean()), ci=ci, mitades=[float(net[:h].mean()), float(net[h:].mean())],
                pesimista=float(pes.mean()), control_media=float(ctl.mean()), control_p95=p95, rotacion=float(rot.mean()),
                larga_universo=float(lu.mean()), criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                criterio='docs/p131_estacionalidad_acciones_criterio.md (4563eac)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        rng = np.random.default_rng(1)
        R = rng.normal(0, .08, (252, 400))
        z = evaluate(R, 120, 252, False, 'SELFTEST azar')
        S = rng.normal(0, .02, (12, 400))
        p = evaluate(R + S[np.arange(252) % 12], 120, 252, False, 'SELFTEST con estacionalidad puesta')
        R2 = R.copy()
        R2[200:] = 9
        causal = all(np.array_equal(signal(R, 200, k), signal(R2, 200, k), equal_nan=True) for k in range(12))
        print('causal', causal)
        sys.exit(0 if p['PASA'] and not z['PASA'] and causal else 1)
    out = os.path.join(ROOT, 'docs', 'p131_estacionalidad_acciones_resultado.json')
    guard(a.reserved, out)
    cal, P, _ = load()
    ms, R = month_returns(cal, P)
    lo, hi = ('2016-01', '2026-11') if a.reserved else ('2005-01', '2015-12')
    r = evaluate(R, ms.index(lo), ms.index(hi) + 1, a.reserved, 'RESERVA' if a.reserved else 'DESCUBRIMIENTO')
    json.dump(r, open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
