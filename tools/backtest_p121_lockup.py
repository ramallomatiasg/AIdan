"""P121 — fin del lock-up de las salidas a bolsa (corto alrededor del día 180).
Criterio: docs/p121_lockup_criterio.md (84f7a4a). Leer contra eso.

Read-only, sin MT5, sin la DB de AIdan. Lee .cache_p121/idx_*.json (424B4 de EDGAR), company_tickers.json de
.cache_p17/ y baja precios de Yahoo a .cache_p121/px/ (solo del período que se mide).
    python tools/backtest_p121_lockup.py --fetch      # precios del descubrimiento
    python tools/backtest_p121_lockup.py              # descubrimiento 2012-2019
    python tools/backtest_p121_lockup.py --reserved   # 2020-2026: se niega si no paso (baja sus precios recién ahí)
"""
import argparse
import datetime as dt
import glob
import json
import os
import random
import sys
import time
from bisect import bisect_left
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
D = os.path.join(ROOT, '.cache_p121')
PX = os.path.join(D, 'px')
OUT = os.path.join(ROOT, 'docs', 'p121_lockup_resultado.json')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
COST, COST_PES = 0.0050, 0.0100
DESC = ('2012-01-01', '2019-12-31', '2016-01-01')
RES = ('2020-01-01', '2026-05-15', '2023-01-01')
N_CTRL, N_BOOT, SEED = 20, 5000, 20261214


def candidates(a, b):
    rows = []
    for p in glob.glob(os.path.join(D, 'idx_*.json')):
        rows += json.load(open(p))
    ct = json.load(open(os.path.join(ROOT, '.cache_p17', 'company_tickers.json')))
    cik2t = {}
    for v in ct.values():
        cik2t.setdefault(v['cik_str'], v['ticker'].replace('.', '-'))
    first = {}
    for r in sorted(rows, key=lambda r: r['date']):
        first.setdefault(r['cik'], r)
    out, cnt = [], {'spac': 0, 'sin_ticker': 0}
    for cik, r in first.items():
        if not (a <= r['date'] <= b):
            continue
        if 'acquisition' in r['name'].lower():
            cnt['spac'] += 1
            continue
        if cik not in cik2t:
            cnt['sin_ticker'] += 1
            continue
        out.append({'cik': cik, 'tk': cik2t[cik], 'date': r['date'], 'name': r['name']})
    return out, cnt


def yahoo(tk, p1, p2):
    p = os.path.join(PX, f'{tk}.json')
    if os.path.exists(p):
        return json.load(open(p))
    px = {}
    for k in range(3):
        try:
            r = requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{tk}',
                             params={'period1': p1, 'period2': p2, 'interval': '1d'}, headers=UA, timeout=30)
            if r.status_code == 404:
                break
            r.raise_for_status()
            res = r.json()['chart']['result'][0]
            ts = res.get('timestamp') or []
            adj = res['indicators'].get('adjclose', [{}])[0].get('adjclose') or res['indicators']['quote'][0]['close']
            px = {time.strftime('%Y-%m-%d', time.gmtime(t)): a for t, a in zip(ts, adj) if a}
            break
        except Exception:
            time.sleep(2 + 2 * k)
    json.dump(px, open(p, 'w'))
    return px


def ts(d):
    return int(dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp())


def fetch(per):
    os.makedirs(PX, exist_ok=True)
    cands, _ = candidates(per[0], per[1])
    yahoo('IWM', ts('2011-01-01'), ts('2026-12-12'))

    def one(c):
        f = dt.date.fromisoformat(c['date'])
        yahoo(c['tk'], ts((f - dt.timedelta(days=30)).isoformat()), ts((f + dt.timedelta(days=420)).isoformat()))
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, cands))
    print('precios bajados:', len(cands))


def event(c, iwm, rng):
    p = json.load(open(os.path.join(PX, f'{c["tk"]}.json'))) if os.path.exists(os.path.join(PX, f'{c["tk"]}.json')) else {}
    if not p:
        return None, 'sin_precio'
    days = sorted(p)
    f = dt.date.fromisoformat(c['date'])
    d0 = dt.date.fromisoformat(days[0])
    if not (f - dt.timedelta(days=3) <= d0 <= f + dt.timedelta(days=7)):
        return None, 'no_es_ipo'
    li = bisect_left(days, (d0 + dt.timedelta(days=180)).isoformat())
    if li >= len(days) or li - 10 < 0 or li + 5 >= len(days):
        return None, 'ventana_incompleta'

    def short(i, j):
        a, b = days[i], days[j]
        if a not in iwm or b not in iwm:
            return None
        return -((p[b] / p[a] - 1) - (iwm[b] / iwm[a] - 1))
    g = short(li - 10, li + 5)
    if g is None:
        return None, 'ventana_incompleta'
    pre, post = short(li - 10, li), short(li, li + 5)
    lo, hi = 60, min(300, len(days) - 16)
    starts = [i for i in range(lo, hi + 1) if i + 15 < li - 10 or i > li + 5]
    ctrl = [x for x in (short(i, i + 15) for i in rng.sample(starts, min(N_CTRL, len(starts)))) if x is not None] \
        if starts else []
    return {'tk': c['tk'], 'd0': days[0], 'L': days[li], 'm': days[li][:7], 'g': g, 'pre': pre, 'post': post,
            'ctrl': float(np.mean(ctrl)) if ctrl else None}, 'ok'


def boot_month(ev, key, seed=1):
    by = {}
    for e in ev:
        by.setdefault(e['m'], []).append(key(e))
    groups = list(by.values())
    r = np.random.default_rng(seed)
    ms = []
    for _ in range(N_BOOT):
        pick = r.integers(0, len(groups), len(groups))
        v = np.concatenate([groups[i] for i in pick])
        ms.append(v.mean())
    return float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))


def run(per, label):
    cands, cnt = candidates(per[0], per[1])
    iwm = json.load(open(os.path.join(PX, 'IWM.json')))
    rng = random.Random(SEED)
    ev, why = [], {}
    for c in sorted(cands, key=lambda c: c['date']):
        e, w = event(c, iwm, rng)
        why[w] = why.get(w, 0) + 1
        if e:
            ev.append(e)
    print(f'P121 lock-up — {label}: candidatas {len(cands)} (excluidas antes: SPAC {cnt["spac"]}, '
          f'sin ticker hoy {cnt["sin_ticker"]}) · {why}')
    if len(ev) < 25:
        print('  n<25 ⇒ SIN VEREDICTO')
        return {'pasa': False, 'n': len(ev), 'sin_veredicto': True}
    g = np.array([e['g'] for e in ev])
    net, pes = g - COST, g - COST_PES
    ci = boot_month(ev, lambda e: e['g'] - COST)
    first = np.array([e['L'] < per[2] for e in ev])
    h1, h2 = net[first].mean(), net[~first].mean()
    wc = [e for e in ev if e['ctrl'] is not None]
    diff = np.array([e['g'] - e['ctrl'] for e in wc])
    cid = boot_month(wc, lambda e: e['g'] - e['ctrl'], 2)
    print(f'  n={len(ev)}  corto bruto {g.mean()*100:+.3f}%  neto {net.mean()*100:+.3f}%  mediana {np.median(net)*100:+.3f}%'
          f'  ganadas {np.mean(net > 0)*100:.0f}%')
    print(f'  CI95 por mes [{ci[0]*100:+.3f}, {ci[1]*100:+.3f}]  mitades {h1*100:+.3f} / {h2*100:+.3f}  '
          f'pesimista {pes.mean()*100:+.3f}%')
    print(f'  control (misma acción, días 60-300): {np.mean([e["ctrl"] for e in wc])*100:+.3f}%  '
          f'diferencia {diff.mean()*100:+.3f}%  CI95 [{cid[0]*100:+.3f}, {cid[1]*100:+.3f}]  (n={len(wc)})')
    print(f'  descriptivo: corto L-10→L {np.mean([e["pre"] for e in ev])*100:+.3f}%  · L→L+5 '
          f'{np.mean([e["post"] for e in ev])*100:+.3f}%  · peor {g.min()*100:+.1f}%  mejor {g.max()*100:+.1f}%')
    yr = {}
    for e, v in zip(ev, net):
        yr.setdefault(e['L'][:4], []).append(v)
    print('  por año:', ' · '.join(f'{y} {np.mean(v)*100:+.2f} (n={len(v)})' for y, v in sorted(yr.items())))
    checks = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_mitades>0': h1 > 0 and h2 > 0,
              '4_pesimista>0': pes.mean() > 0, '5_control_CI>0': diff.mean() > 0 and cid[0] > 0}
    if label == 'reserva':
        checks = {k: v for k, v in checks.items() if k[0] in '125'}
    for k, v in checks.items():
        print(f'   [{"OK " if v else "NO "}] {k}')
    pasa = all(checks.values())
    print('  =>', 'PASA' if pasa else 'NO PASA')
    return {'pasa': bool(pasa), 'n': len(ev), 'filtros': why, 'checks': {k: bool(v) for k, v in checks.items()},
            'gross': float(g.mean()), 'net': float(net.mean()), 'ci': ci, 'halves': [float(h1), float(h2)],
            'pes': float(pes.mean()), 'diff': float(diff.mean()), 'ci_diff': cid}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    if a.reserved:
        if not os.path.exists(OUT) or not json.load(open(OUT)).get('desc', {}).get('pasa'):
            sys.exit('El descubrimiento no PASÓ: la reserva no se mira (criterio).')
        fetch(RES)
        res = json.load(open(OUT))
        res['res'] = run(RES, 'reserva')
    elif a.fetch:
        fetch(DESC)
        return
    else:
        res = {'desc': run(DESC, 'descubrimiento')}
    json.dump(res, open(OUT, 'w'), indent=1)


if __name__ == '__main__':
    main()
