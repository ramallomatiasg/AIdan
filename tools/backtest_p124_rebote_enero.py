"""P124 — rebote de enero de los perdedores por venta fiscal.
Criterio: docs/p124_rebote_enero_criterio.md (d4e37ca). Leer contra eso.

Read-only, sin MT5, sin la DB de AIdan. Solo lee .cache_p113/ (Yahoo, S&P 500 actual + SPY).
    python tools/backtest_p124_rebote_enero.py             # descubrimiento 2000-2012
    python tools/backtest_p124_rebote_enero.py --reserved  # 2013-2025: se niega si no paso
"""
import argparse
import datetime as dt
import json
import os
import random
import sys
from bisect import bisect_right

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
D = os.path.join(ROOT, '.cache_p113')
OUT = os.path.join(ROOT, 'docs', 'p124_rebote_enero_resultado.json')
COST, COST_PES = 0.0020, 0.0040
DESC, RES = range(2000, 2013), range(2013, 2026)
N_CTRL, N_BOOT, SEED = 200, 5000, 20261214


def load_all():
    spy = json.load(open(os.path.join(D, 'SPY.json')))
    px = {}
    for f in os.listdir(D):
        if f.startswith('si_') or not f.endswith('.json') or f == 'SPY.json':
            continue
        px[f[:-5]] = json.load(open(os.path.join(D, f)))
    return spy, px


def last_le(cal, day):
    i = bisect_right(cal, day)
    return cal[i - 1] if i else None


def third_friday(y):
    d = dt.date(y, 12, 1)
    d += dt.timedelta(days=(4 - d.weekday()) % 7)
    return (d + dt.timedelta(days=14)).isoformat()


def ret(p, a, b):
    if a in p and b in p and p[a] > 0:
        return p[b] / p[a] - 1
    return None


def year_row(y, cal, spy, px, rng):
    f0 = last_le(cal, f'{y - 1}-12-31')
    f1 = last_le(cal, f'{y}-12-15')
    ent = last_le(cal, third_friday(y))
    jan = [d for d in cal if d.startswith(f'{y + 1}-01')]
    if len(jan) < 10:
        return None
    ex = jan[9]
    form = {t: ret(p, f0, f1) for t, p in px.items()}
    form = {t: r for t, r in form.items() if r is not None}
    k = len(form) // 10
    ranked = sorted(form, key=form.get)
    los, win = ranked[:k], ranked[-k:]
    spy_r = ret(spy, ent, ex)

    def basket(names, a, b, sref):
        rs = [ret(px[t], a, b) for t in names]
        rs = [r for r in rs if r is not None]
        return (np.mean(rs) - sref, len(names) - len(rs)) if rs else (None, len(names))

    exc, miss = basket(los, ent, ex, spy_r)
    wexc, _ = basket(win, ent, ex, spy_r)
    pre, _ = basket(los, f1, ent, ret(spy, f1, ent))
    # control: mismas perdedoras, ventanas de igual largo en Y+1 entre 1-feb y fin antes del 30-nov
    L = cal.index(ex) - cal.index(ent)
    yc = [d for d in cal if d.startswith(f'{y + 1}-') and d >= f'{y + 1}-02-01']
    starts = [i for i, d in enumerate(yc) if i + L < len(yc) and yc[i + L] < f'{y + 1}-11-30']
    ctrl = []
    for _ in range(N_CTRL):
        i = rng.choice(starts)
        c, _ = basket(los, yc[i], yc[i + L], ret(spy, yc[i], yc[i + L]))
        if c is not None:
            ctrl.append(c)
    return {'y': y, 'n_rank': len(form), 'k': k, 'miss': miss, 'entry': ent, 'exit': ex,
            'exc': exc, 'win_exc': wexc, 'pre': pre, 'ctrl': float(np.mean(ctrl)) if ctrl else None}


def boot(v, seed=1):
    r = np.random.default_rng(seed)
    v = np.asarray(v)
    m = [r.choice(v, len(v)).mean() for _ in range(N_BOOT)]
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def run(years, label, mid):
    spy, px = load_all()
    cal = sorted(spy)
    rng = random.Random(SEED)
    rows = [r for r in (year_row(y, cal, spy, px, rng) for y in years) if r and r['exc'] is not None]
    g = np.array([r['exc'] for r in rows])
    net, pes = g - COST, g - COST_PES
    diff = np.array([r['exc'] - r['ctrl'] for r in rows])
    ci, cid = boot(net), boot(diff, 2)
    h1 = net[[r['y'] < mid for r in rows]].mean()
    h2 = net[[r['y'] >= mid for r in rows]].mean()
    print(f'P124 rebote de enero — {label}: {len(rows)} años, acciones en el ranking {rows[0]["n_rank"]}-{rows[-1]["n_rank"]}')
    for r in rows:
        print(f'  {r["y"]}: {r["entry"]}→{r["exit"]} k={r["k"]} sin precio {r["miss"]}  exceso bruto {r["exc"]*100:+.2f}%'
              f'  control {r["ctrl"]*100:+.2f}%  ganadoras {r["win_exc"]*100:+.2f}%  previo {r["pre"]*100:+.2f}%')
    print(f'  exceso neto medio {net.mean()*100:+.3f}%  CI95 [{ci[0]*100:+.3f}, {ci[1]*100:+.3f}]  '
          f'mitades {h1*100:+.3f} / {h2*100:+.3f}  pesimista {pes.mean()*100:+.3f}%')
    print(f'  vs control: diferencia {diff.mean()*100:+.3f}%  CI95 [{cid[0]*100:+.3f}, {cid[1]*100:+.3f}]  '
          f'(control medio {np.mean([r["ctrl"] for r in rows])*100:+.3f}%)')
    print(f'  descriptivo: ganadoras {np.mean([r["win_exc"] for r in rows])*100:+.3f}%  '
          f'previo 15-dic→entrada {np.mean([r["pre"] for r in rows])*100:+.3f}%')
    checks = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_mitades>0': h1 > 0 and h2 > 0,
              '4_pesimista>0': pes.mean() > 0, '5_control_CI>0': diff.mean() > 0 and cid[0] > 0}
    if label == 'reserva':
        checks = {k: v for k, v in checks.items() if k[0] in '125'}
    for k, v in checks.items():
        print(f'   [{"OK " if v else "NO "}] {k}')
    pasa = all(checks.values())
    print('  =>', 'PASA' if pasa else 'NO PASA')
    return {'pasa': bool(pasa), 'checks': {k: bool(v) for k, v in checks.items()}, 'net_mean': float(net.mean()),
            'ci': ci, 'diff_mean': float(diff.mean()), 'ci_diff': cid, 'halves': [float(h1), float(h2)],
            'pes': float(pes.mean()), 'rows': rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    if a.reserved:
        if not os.path.exists(OUT) or not json.load(open(OUT)).get('desc', {}).get('pasa'):
            sys.exit('El descubrimiento no PASÓ: la reserva no se mira (criterio).')
        res = json.load(open(OUT))
        res['res'] = run(RES, 'reserva', 2019)
    else:
        res = {'desc': run(DESC, 'descubrimiento', 2007)}
    json.dump(res, open(OUT, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
