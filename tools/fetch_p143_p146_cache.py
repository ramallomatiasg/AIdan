"""Baja el cache de P143 (CNDR de Cboe, ^SP500TR), P145 (MINT, SPY, HYG) y P146 (FRED DGS1/2/7/10, SHY, IEF).
Read-only respecto de AIdan: sin MT5, no toca la DB. Solo imprime cobertura, ningún retorno.
  python tools/fetch_p143_p146_cache.py
"""
import json
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, UA, fred, yahoo  # noqa: E402

CBOE = 'https://cdn.cboe.com/api/global/us_indices/daily_prices/CNDR_History.csv'


def cndr(d):
    r = requests.get(CBOE, headers=UA, timeout=60)
    r.raise_for_status()
    px = {}
    for line in r.text.splitlines()[1:]:
        k, v = line.split(',')
        m, dd, y = k.split('/')
        px[f'{y}-{m}-{dd}'] = float(v)
    json.dump(px, open(os.path.join(d, 'CNDR.json'), 'w'))
    ks = sorted(px)
    print('CNDR', len(ks), ks[0], ks[-1])


if __name__ == '__main__':
    D = {p: os.path.join(ROOT, f'.cache_{p}') for p in ('p143', 'p145', 'p146')}
    for d in D.values():
        os.makedirs(d, exist_ok=True)
    cndr(D['p143'])
    yahoo('^SP500TR', D['p143'])
    for t in ('MINT', 'SPY', 'HYG'):
        yahoo(t, D['p145'])
    for s in ('DGS1', 'DGS2', 'DGS7', 'DGS10'):
        fred(s, D['p146'])
    for t in ('SHY', 'IEF'):
        yahoo(t, D['p146'])
