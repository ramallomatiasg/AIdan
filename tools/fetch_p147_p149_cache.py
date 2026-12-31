"""Baja el cache de P147 (cuota del LLP de Lighter, precio y funding de LIT), P148 (BOXX, BIL, SPY) y P149 (USFR, BIL, SPY) + DTB3.
Read-only respecto de AIdan: sin MT5, sin claves, no toca la DB. Solo imprime cobertura, ningún retorno.
  python tools/fetch_p147_p149_cache.py
"""
import datetime as dt
import json
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, UA, fred, yahoo  # noqa: E402

API = 'https://mainnet.zklighter.elliot.ai/api/v1/'
LLP, LIT_PERP, LIT_SPOT = 281474976710654, 120, 2049


def get(path, **k):
    r = requests.get(API + path, params=k, headers=UA, timeout=60)
    r.raise_for_status()
    return r.json()


def day(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).date().isoformat()


def lighter(d):
    sp = get('account', by='index', value=LLP)['accounts'][0]['pool_info']['share_prices']
    now = int(time.time())
    rng = dict(resolution='1d', count_back=500)
    ms = dict(start_timestamp=(now - 450 * 86400) * 1000, end_timestamp=now * 1000)
    out = {'llp': {day(x['timestamp']): x['share_price'] for x in sp}}
    for n, m in (('lit_perp', LIT_PERP), ('lit_spot', LIT_SPOT)):
        out[n] = {day(x['t'] / 1000): x['c'] for x in get('candles', market_id=m, **ms, **rng)['c']}
    # el dato diario de funding NO es la suma del día (verificado 30-dic): se baja por hora y se suma, + = pagan los largos
    hr, t = {}, now - 380 * 86400
    while t < now:
        for x in get('fundings', market_id=LIT_PERP, resolution='1h', start_timestamp=t, end_timestamp=t + 7 * 86400, count_back=170)['fundings']:
            hr[x['timestamp']] = float(x['rate']) / 100 * (1 if x['direction'] == 'long' else -1)
        t += 7 * 86400
        time.sleep(.2)
    fu, n = {}, {}
    for ts, v in hr.items():
        fu[day(ts)] = fu.get(day(ts), 0) + v
        n[day(ts)] = n.get(day(ts), 0) + 1
    out['lit_funding'] = fu
    print('horas de funding por día distintas de 24:', {k: v for k, v in sorted(n.items()) if v != 24})
    json.dump(out, open(os.path.join(d, 'lighter.json'), 'w'))
    for k, v in out.items():
        print(k, len(v), min(v), max(v))
    # signo del funding: con el perpetuo por encima del spot deberían pagar los largos
    c = {}
    for k in set(out['lit_perp']) & set(out['lit_spot']) & set(out['lit_funding']):
        key = ('perp>spot' if out['lit_perp'][k] > out['lit_spot'][k] else 'perp<=spot', 'pagan largos' if out['lit_funding'][k] > 0 else 'pagan cortos')
        c[key] = c.get(key, 0) + 1
    print('signo del funding', c)


if __name__ == '__main__':
    D = {p: os.path.join(ROOT, f'.cache_{p}') for p in ('p147', 'p148', 'p149')}
    for d in D.values():
        os.makedirs(d, exist_ok=True)
    lighter(D['p147'])
    for p, t in (('p148', 'BOXX'), ('p149', 'USFR')):
        for s in (t, 'BIL', 'SPY'):
            yahoo(s, D[p])
    fred('DTB3', D['p148'])
