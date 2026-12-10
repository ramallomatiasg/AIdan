"""P113 — días para cubrir (FINRA) en el S&P 500 actual: largo el decil más bajo, corto el más alto, quincenal.

Criterio declarado antes de medir: docs/p113_short_interest_finra_criterio.md (990dfb6).
Read-only: sin MT5, no toca la DB. Datos: .cache_p113/ (FINRA si_*.json + Yahoo adjclose).

  python tools/backtest_p113_short_interest.py              # entradas ene-2018 -> dic-2021
  python tools/backtest_p113_short_interest.py --reserved   # ene-2022 -> nov-2026, solo si pasó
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
from backtest_p108_angeles_caidos import bootci  # noqa: E402

C = os.path.join(ROOT, '.cache_p113')
COST, PESS, SEED, NRAND, LAG = 0.0005, 0.0010, 20261209, 1000, 10


def load():
    tk = open(os.path.join(C, 'tickers.txt')).read().split()
    si, px = {}, {}
    for s in tk:
        f1, f2 = os.path.join(C, f'si_{s}.json'), os.path.join(C, f"{s.replace('.', '-')}.json")
        if os.path.exists(f1) and os.path.exists(f2):
            si[s], px[s] = json.load(open(f1)), json.load(open(f2))
    return tk, si, px, json.load(open(os.path.join(C, 'SPY.json')))


def periods(si, spy):
    cal = sorted(spy)
    sett = sorted({d for v in si.values() for d in v})
    ent = []
    for S in sett:
        tgt = (dt.date.fromisoformat(S) + dt.timedelta(days=LAG)).isoformat()
        i = bisect.bisect_left(cal, tgt)
        if i < len(cal):
            ent.append((S, cal[i]))
    return [(S, e, ent[k + 1][1]) for k, (S, e) in enumerate(ent[:-1])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p113_short_interest_resultado.json')
    guard(a.reserved, out)
    tk, si, px, spy = load()
    per = ('2022-01', '2026-11') if a.reserved else ('2018-01', '2021-12')
    rows, rets_all, prev = [], [], (set(), set())
    for S, e, x in periods(si, spy):
        if not per[0] <= e[:7] <= per[1]:
            continue
        el = [(v[S][0] / v[S][1], s) for s, v in si.items()
              if S in v and v[S][1] and v[S][1] > 0 and e in px[s] and x in px[s]]
        if len(el) < 100:
            continue
        el.sort()
        k = len(el) // 10
        lo, hi = [s for _, s in el[:k]], [s for _, s in el[-k:]]
        r = {s: px[s][x] / px[s][e] - 1 for _, s in el}
        turn = lambda new, old: (len(set(new) ^ old) / k) if old else 1.0
        tl, th = turn(lo, prev[0]), turn(hi, prev[1])
        prev = (set(lo), set(hi))
        rl, rh = np.mean([r[s] for s in lo]), np.mean([r[s] for s in hi])
        rows.append(dict(e=e, n=len(el), gross=rl - rh, tl=tl, th=th, rl=rl, rh=rh, spy=spy[x] / spy[e] - 1))
        rets_all.append((np.array([r[s] for _, s in el]), k))
    g = np.array([z['gross'] for z in rows])
    tcost = np.array([z['tl'] + z['th'] for z in rows])
    net, pes = g - COST * tcost, g - PESS * tcost
    n, h = len(g), len(g) // 2
    rng = np.random.default_rng(SEED)
    ci = bootci(net, rng)
    rnd = []
    for _ in range(NRAND):
        v = []
        for arr, k in rets_all:
            p = rng.permutation(len(arr))
            v.append(arr[p[:k]].mean() - arr[p[-k:]].mean())
        rnd.append(np.mean(v))
    p95 = float(np.percentile(rnd, 95))
    lo_spy = np.array([z['rl'] - z['spy'] for z in rows]) - COST * np.array([z['tl'] for z in rows])
    hi_spy = np.array([z['rh'] - z['spy'] for z in rows])
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P113 {tag}: {n} períodos ({rows[0]["e"]} -> {rows[-1]["e"]}), acciones por período '
          f'{min(z["n"] for z in rows)}-{max(z["n"] for z in rows)}, rotación media {tcost.mean() / 2:.0%} por pata')
    print(f'  largo-corto bruto {g.mean():+.3%}/período  neto {net.mean():+.3%}  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  '
          f'mitades {net[:h].mean():+.3%} / {net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    print(f'  azar: p95 {p95:+.3%} (media {np.mean(rnd):+.3%})')
    print(f'  descriptivo: decil bajo - SPY neto {lo_spy.mean():+.3%}/período ({lo_spy.mean() * 24:+.1%}/año aprox) · '
          f'decil alto - SPY {hi_spy.mean():+.3%}')
    crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
            '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0,
            '5_bruto>p95_azar': g.mean() > p95}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '125'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P113 {tag}: {"PASA" if ok else "NO PASA"}  (cobertura: {len(si)} de {len(tk)} tickers con datos)')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(periodos=n, desde=rows[0]['e'], hasta=rows[-1]['e'], tickers=len(si), de=len(tk),
                   bruto=float(g.mean()), neto=float(net.mean()), ci=list(ci),
                   mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()), p95_azar=p95,
                   bajo_menos_spy=float(lo_spy.mean()), alto_menos_spy=float(hi_spy.mean()),
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p113_short_interest_finra_criterio.md (990dfb6)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
