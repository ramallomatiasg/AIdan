"""P103 — largo las del S&P 100 con ex-dividendo en el mismo mes del año anterior, corto el resto (mensual).

Criterio declarado antes de medir: docs/p103_mes_dividendo_criterio.md (861004d).
Read-only: sin MT5, no toca la DB. Datos: .cache_p103/<TICKER>.json (adjclose Yahoo) y <TICKER>_div.json (ex-div).

  python tools/backtest_p103_mes_dividendo.py              # ene-2001 -> dic-2012
  python tools/backtest_p103_mes_dividendo.py --reserved   # ene-2013 -> nov-2026, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

COST, PESS = 0.0005, 0.0010
BOOT, NRAND, SEED, BLK, MINLEG = 5000, 1000, 20261204, 6, 10


def month_add(m, k):
    y, mo = int(m[:4]), int(m[5:7]) - 1 + k
    return f'{y + mo // 12}-{mo % 12 + 1:02d}'


def load():
    c = os.path.join(ROOT, '.cache_p103')
    tick = open(os.path.join(c, 'tickers.txt')).read().split()
    me, divm, first = {}, {}, {}
    for t in tick:
        p = os.path.join(c, f'{t}.json')
        if not os.path.exists(p):
            continue
        px = json.load(open(p))
        ks = sorted(px)
        first[t] = ks[0][:7]
        for k in ks:  # último cierre de cada mes
            me.setdefault(t, {})[k[:7]] = px[k]
        dp = os.path.join(c, f'{t}_div.json')
        divm[t] = {k[:7] for k in json.load(open(dp))} if os.path.exists(dp) else set()
    return tick, me, divm, first


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p103_mes_dividendo_resultado.json')
    guard(a.reserved, out)
    tick, me, divm, first = load()
    print(f'tickers con datos: {len(me)} de {len(tick)}')
    per = ('2013-01', '2026-11') if a.reserved else ('2001-01', '2012-12')
    m, months = per[0], []
    while m <= per[1]:
        months.append(m)
        m = month_add(m, 1)
    rng = np.random.default_rng(SEED)
    res, nl, ns, rets_all, longmask_all, lo_vs_all = [], [], [], [], [], []
    prev_w = {}
    turn = []
    used = []
    for m in months:
        pm = month_add(m, -1)
        elig = [t for t in me if pm in me[t] and m in me[t] and first[t] <= month_add(pm, -13)]
        L = [t for t in elig if month_add(m, -12) in divm[t]]
        S = [t for t in elig if t not in L]
        if len(L) < MINLEG or len(S) < MINLEG:
            continue
        r = {t: me[t][m] / me[t][pm] - 1 for t in elig}
        rl, rs = np.mean([r[t] for t in L]), np.mean([r[t] for t in S])
        w = {t: 1 / len(L) for t in L}
        w.update({t: -1 / len(S) for t in S})
        turn.append(sum(abs(w.get(t, 0) - prev_w.get(t, 0)) for t in set(w) | set(prev_w)))
        prev_w = w
        res.append(rl - rs)
        nl.append(len(L))
        ns.append(len(S))
        rets_all.append(np.array([r[t] for t in elig]))
        longmask_all.append(len(L))
        lo_vs_all.append(rl - np.mean(list(r.values())))
        used.append(m)
    g = np.array(res)
    tv = np.array(turn)
    net, pes = g - COST * tv, g - PESS * tv
    n = len(g)
    h = n // 2
    nb, stt = int(np.ceil(n / BLK)), np.arange(0, n - BLK + 1)
    bs = np.sort([net[np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]].mean()
                  for _ in range(BOOT)])
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    rnd = []
    for _ in range(NRAND):
        acc = 0.0
        for ra, k in zip(rets_all, longmask_all):
            ix = rng.permutation(ra.size)
            acc += ra[ix[:k]].mean() - ra[ix[k:]].mean()
        rnd.append(acc / n)
    p95 = float(np.percentile(rnd, 95))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P103 {tag}: {n} meses ({used[0]} -> {used[-1]})  pata larga {np.mean(nl):.0f} acciones, corta '
          f'{np.mean(ns):.0f}  rotación media {tv.mean():.2f}')
    print(f'  media bruta {g.mean():+.3%}  neta {net.mean():+.3%}  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades '
          f'{net[:h].mean():+.3%} / {net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}  positivos {(net > 0).mean():.0%}')
    print(f'  azar: mediana {np.median(rnd):+.3%}  p95 {p95:+.3%}')
    print(f'  descriptivo: pata larga vs promedio de elegibles {np.mean(lo_vs_all):+.3%}/mes')
    for y in sorted({u[:4] for u in used}):
        mk = np.array([u[:4] == y for u in used])
        print(f'    {y}: {net[mk].mean():+.2%}/mes', end='')
    print()
    if a.reserved:
        crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '5_azar_p95': g.mean() > p95}
    else:
        crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
                '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0,
                '5_azar_p95': g.mean() > p95}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P103 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=[used[0], used[-1]], bruta=float(g.mean()), neta=float(net.mean()), ci=list(ci),
                   mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()), azar_p95=p95,
                   larga_vs_todas=float(np.mean(lo_vs_all)), criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p103_mes_dividendo_criterio.md (861004d)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
