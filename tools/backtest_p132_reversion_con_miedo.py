"""P132 — reversión semanal entre acciones del S&P 500 solo con VIX alto (Nagel 2012).

Criterio declarado antes de medir: docs/p132_reversion_con_miedo_criterio.md (efa8a3c).
Read-only: sin MT5, no toca la DB. Datos: .cache_p113/ (Yahoo adjclose) y .cache_p114/^VIX.json.

  python tools/backtest_p132_reversion_con_miedo.py [--selftest | --reserved]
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
from backtest_p128_rebalanceo_rsp import load  # noqa: E402

COST, PESS, BOOT, BLK, SEED, REPS = 0.0010, 0.0015, 5000, 4, 20261225, 1000


def week_ends(cal):
    wk = [dt.date.fromisoformat(d).isocalendar()[:2] for d in cal]
    return [i for i in range(len(cal) - 1) if wk[i] != wk[i + 1]]


def fear(cal, vix):
    """activo[i]: VIX en cal[i] (o último previo) > percentil 80 de su historia hasta el día anterior."""
    vd = sorted(vix)
    vv = [vix[d] for d in vd]
    hist, thr = [], []
    for v in vv:
        thr.append(hist[int(.8 * (len(hist) - 1))] if len(hist) >= 1000 else np.inf)
        bisect.insort(hist, v)
    out = []
    for d in cal:
        i = bisect.bisect_right(vd, d) - 1
        out.append(i >= 0 and vv[i] > thr[i])
    return out


def run(cal, P, spy, act, lo, hi, rng):
    U = week_ends(cal)
    rows, dates, w0 = [], [], np.zeros(P.shape[1])
    rnd = []
    for a, u, x in zip(U[:-2], U[1:-1], U[2:]):
        if not lo <= cal[u] <= hi:
            continue
        p = u - 1
        on = act[p] and p > a
        j = np.nonzero(~np.isnan(P[a]) & ~np.isnan(P[p]) & ~np.isnan(P[u]) & ~np.isnan(P[x]))[0] if p > a else []
        w = np.zeros(P.shape[1])
        g = np.nan
        L = S = m = np.nan
        if len(j) >= 100:
            o = j[np.argsort(P[p, j] / P[a, j], kind='stable')]
            q = len(o) // 10
            r = P[x, j] / P[u, j] - 1
            L, S = float((P[x, o[:q]] / P[u, o[:q]] - 1).mean()), float((P[x, o[-q:]] / P[u, o[-q:]] - 1).mean())
            g, m = L - S, float(spy[x] / spy[u] - 1)
            if on:
                w[o[:q]], w[o[-q:]] = 1 / q, -1 / q
                k = np.argpartition(rng.random((REPS, len(j))), (q, 2 * q), axis=1)
                rnd.append(r[k[:, :q]].mean(1) - r[k[:, q:2 * q]].mean(1))
        on = on and len(j) >= 100
        rows.append((on, g, float(np.abs(w - w0).sum()), L - m, S - m, len(j)))
        dates.append(cal[u])
        w0 = w
    return dates, np.array(rows, float), np.array(rnd)


def evaluate(cal, P, spy, act, lo, hi, reserved, tag):
    rng = np.random.default_rng(SEED)
    D, z, rnd = run(cal, P, spy, act, lo, hi, rng)
    on, g, rot = z[:, 0] == 1, z[:, 1], z[:, 2]
    gg = np.where(on, np.nan_to_num(g), 0.0)
    net, pes = gg - rot * COST, gg - rot * PESS
    n, h = len(net), len(net) // 2
    nb = -(-n // BLK)
    ix = (rng.integers(0, n - BLK + 1, (BOOT, nb))[:, :, None] + np.arange(BLK)).reshape(BOOT, -1)[:, :n]
    ci = [float(q) for q in np.percentile(net[ix].mean(1), [2.5, 97.5])]
    p95 = float(np.percentile(rnd.mean(0), 95))
    off = ~on & ~np.isnan(g)
    g0 = np.nan_to_num(g)
    ca, cb = on[ix].sum(1), off[ix].sum(1)
    good = (ca > 0) & (cb > 0)
    dif = (g0 * on)[ix].sum(1)[good] / ca[good] - (g0 * off)[ix].sum(1)[good] / cb[good]
    cd = [float(q) for q in np.percentile(dif, [2.5, 97.5])]
    ga, gb = float(g[on].mean()), float(g[off].mean())
    eq = np.cumprod(1 + net)
    dd = float((eq / np.maximum.accumulate(np.r_[1, eq])[1:] - 1).min())
    print(f'== P132 {tag}: {n} semanas, activas {on.sum()} ({D[0]} -> {D[-1]}), acciones {int(z[on, 5].min())}-{int(z[on, 5].max())}')
    print(f'  por semana activa: bruto {ga:+.3%}  costo {rot.sum() * COST / on.sum():.3%}  neto {net.sum() / on.sum():+.3%}')
    print(f'  todas las semanas: neto {net.mean():+.3%} ({net.mean() * 52:+.1%}/año)  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades '
          f'{net[:h].mean():+.3%} / {net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    print(f'  control A p95 {p95:+.3%} · control B (sin miedo) {gb:+.3%} · diferencia {ga - gb:+.3%} CI95 [{cd[0]:+.3%}, {cd[1]:+.3%}]')
    print(f'  descriptivo: perdedoras-SPY {z[on, 3].mean():+.3%} · ganadoras-SPY {z[on, 4].mean():+.3%} · peor semana {net.min():+.1%} · caída máx {dd:.1%}')
    ys = sorted({d[:4] for d in D})
    print('  por año (activas, neto): ' + '  '.join(
        f"{y} {int(on[[d[:4] == y for d in D]].sum())}/{net[[d[:4] == y for d in D]].sum():+.1%}" for y in ys))
    crit = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0,
            '4_pesimista>0': pes.mean() > 0, '5_bruto>p95_azar': ga > p95, '6_dif_sin_miedo_CI_inf>0': cd[0] > 0}
    if reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '1256'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P132 {tag}: {"PASA" if ok else "NO PASA"}')
    return dict(semanas=n, activas=int(on.sum()), bruto_activa=ga, neto_activa=float(net.sum() / on.sum()), neto=float(net.mean()), ci=ci,
                mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()), control_azar_p95=p95,
                sin_miedo=gb, dif_ci=cd, caida=dd, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                criterio='docs/p132_reversion_con_miedo_criterio.md (efa8a3c)')


def selftest():
    rng = np.random.default_rng(2)
    cal, d = [], dt.date(2000, 1, 3)
    while len(cal) < 2500:
        if d.weekday() < 5:
            cal.append(d.isoformat())
        d += dt.timedelta(days=1)
    vix, dv = {}, dt.date(1990, 1, 2)
    v = 20.0
    while dv.isoformat() <= cal[-1]:
        if dv.weekday() < 5:
            v += .05 * (20 - v) + rng.normal(0, 1)
            vix[dv.isoformat()] = v
        dv += dt.timedelta(days=1)
    act = fear(cal, vix)
    U = week_ends(cal)
    r = rng.normal(0, .02, (len(cal), 300))
    z = evaluate(cal, np.exp(np.cumsum(r, 0)), np.ones(len(cal)), act, cal[0], cal[-1], False, 'SELFTEST azar')
    for a, u in zip(U[:-1], U[1:]):
        if act[u - 1] and u + 1 < len(cal):
            r[u + 1] -= .25 * r[a + 1:u].sum(0)
    p = evaluate(cal, np.exp(np.cumsum(r, 0)), np.ones(len(cal)), act, cal[0], cal[-1], False, 'SELFTEST con reversión puesta')
    v2 = {k: (x if k <= cal[1000] else 99.) for k, x in vix.items()}
    causal = fear(cal, v2)[:1001] == act[:1001]
    print('causal', causal)
    sys.exit(0 if p['PASA'] and not z['PASA'] and causal else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        selftest()
    out = os.path.join(ROOT, 'docs', 'p132_reversion_con_miedo_resultado.json')
    guard(a.reserved, out)
    cal, P, spy = load()
    act = fear(cal, json.load(open(os.path.join(ROOT, '.cache_p114', '^VIX.json'))))
    lo, hi = ('2013-01-01', '2026-11-30') if a.reserved else ('2000-01-01', '2012-12-31')
    r = evaluate(cal, P, spy, act, lo, hi, a.reserved, 'RESERVA' if a.reserved else 'DESCUBRIMIENTO')
    json.dump(r, open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
