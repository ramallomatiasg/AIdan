"""Baja el cache de P130: tasa de plazo fijo en pesos (BCRA, variable 1189, %TNA diaria desde 2003) y GGAL.BA / GGAL
(Yahoo, para el dólar CCL implícito = GGAL.BA x 10 / GGAL). Read-only respecto de AIdan: sin MT5, no toca la DB.
Escribe .cache_p130/.
  python tools/fetch_p130_cache.py
"""
import json
import os
import sys

import requests
import urllib3

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, UA  # noqa: E402
import time

urllib3.disable_warnings()
BCRA = 'https://api.bcra.gob.ar/estadisticas/v4.0/monetarias/{v}'


def bcra(var, d):
    out, off = {}, 0
    while True:
        r = requests.get(BCRA.format(v=var), params={'desde': '2002-01-01', 'hasta': '2026-12-31', 'limit': 3000,
                                                     'offset': off}, verify=False, timeout=60)
        r.raise_for_status()
        res = r.json()['results']
        rows = res[0]['detalle'] if res and 'detalle' in res[0] else res
        if not rows:
            break
        for x in rows:
            out[x['fecha']] = x['valor']
        if len(rows) < 3000:
            break
        off += 3000
    json.dump(out, open(os.path.join(d, f'bcra_{var}.json'), 'w'))
    ks = sorted(out)
    print(f'bcra {var}: {len(ks)} dias {ks[0]} -> {ks[-1]}')


if __name__ == '__main__':
    d = os.path.join(ROOT, '.cache_p130')
    os.makedirs(d, exist_ok=True)
    bcra(1189, d)
    for t in ('GGAL.BA', 'GGAL'):   # cierre CRUDO (no ajustado): el CCL sale del cociente de precios del mismo día
        r = requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}',
                         params={'period1': 0, 'period2': int(time.time()), 'interval': '1d'}, headers=UA, timeout=60)
        r.raise_for_status()
        res = r.json()['chart']['result'][0]
        px = {time.strftime('%Y-%m-%d', time.gmtime(a)): c for a, c in zip(res['timestamp'],
              res['indicators']['quote'][0]['close']) if c}
        json.dump(px, open(os.path.join(d, f'{t}.json'), 'w'))
        print(t, len(px), min(px), max(px))
