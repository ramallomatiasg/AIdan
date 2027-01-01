"""Baja el cache de P150 (REM, SPY, IEF, HYG), P151 (VWLTX, MUB, SPY) y P152 (PAXG: funding y precios de Binance y Hyperliquid) + DTB3.
Los fondos cerrados municipales de P151 ya están en .cache_p136/. Read-only respecto de AIdan: sin MT5, sin claves, no toca la DB.
Solo imprime cobertura, ningún retorno ni tasa.
  python tools/fetch_p150_p152_cache.py
"""
import datetime as dt
import json
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, UA, fred, yahoo  # noqa: E402

P8H = 8 * 3600 * 1000
T0 = int(dt.datetime(2025, 3, 20, tzinfo=dt.timezone.utc).timestamp() * 1000)
T1 = int(dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)


def day(t):
    return dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime('%Y-%m-%d %H:%M')


def page(get, key, step_ms=1):
    """Pagina hacia adelante; `get(start)` devuelve filas y `key` saca la hora."""
    out, start = {}, T0
    while start < T1:
        r = [x for x in get(start) if key(x) >= start]
        if not r:
            break
        for x in r:
            if key(x) < T1:
                out[key(x)] = x
        start = max(key(x) for x in r) + step_ms
        time.sleep(.3)
    return [out[k] for k in sorted(out)]


def binance(url, **p):
    r = requests.get(url, params=p, headers=UA, timeout=60)
    r.raise_for_status()
    return r.json()


def hl(body):
    for k in range(6):
        r = requests.post('https://api.hyperliquid.xyz/info', json=body, headers=UA, timeout=60)
        if r.status_code == 200:
            return r.json()
        time.sleep(3 + 3 * k)
    r.raise_for_status()


def paxg(d):
    f = page(lambda s: binance('https://fapi.binance.com/fapi/v1/fundingRate', symbol='PAXGUSDT', startTime=s, limit=1000),
             lambda x: int(x['fundingTime']))
    kl = lambda u: page(lambda s: binance(u, symbol='PAXGUSDT', interval='8h', startTime=s, limit=1000), lambda x: int(x[0]))  # noqa: E731
    spot, perp = kl('https://api.binance.com/api/v3/klines'), kl('https://fapi.binance.com/fapi/v1/klines')
    hf = page(lambda s: hl({'type': 'fundingHistory', 'coin': 'PAXG', 'startTime': s}), lambda x: int(x['time']))
    hk = page(lambda s: hl({'type': 'candleSnapshot', 'req': {'coin': 'PAXG', 'interval': '8h', 'startTime': s, 'endTime': T1}}),
              lambda x: int(x['t']))
    out = {'bin': dict(funding=[(int(x['fundingTime']), float(x['fundingRate'])) for x in f], spot=[(int(x[0]), float(x[1])) for x in spot],
                       perp=[(int(x[0]), float(x[1])) for x in perp]),
           'hl': dict(funding=[(int(x['time']), float(x['fundingRate'])) for x in hf], perp=[(int(x['t']), float(x['o'])) for x in hk]),
           'vol': dict(spot=[(int(x[0]), float(x[7])) for x in spot], perp=[(int(x[0]), float(x[7])) for x in perp])}
    json.dump(out, open(os.path.join(d, 'PAXG.json'), 'w'))
    for k in ('bin', 'hl'):
        for n, v in out[k].items():
            g = [b[0] - a[0] for a, b in zip(v, v[1:])]
            c = {}
            for x in g:
                h = round(x / 3600000, 1)
                c[h] = c.get(h, 0) + 1
            print(k, n, len(v), day(v[0][0]), day(v[-1][0]), 'horas entre datos', c)


if __name__ == '__main__':
    D = {p: os.path.join(ROOT, f'.cache_{p}') for p in ('p150', 'p151', 'p152')}
    for d in D.values():
        os.makedirs(d, exist_ok=True)
    for t in ('REM', 'SPY', 'IEF', 'HYG'):
        yahoo(t, D['p150'])
    for t in ('VWLTX', 'MUB', 'SPY'):
        yahoo(t, D['p151'])
    fred('DTB3', D['p150'])
    paxg(D['p152'])
