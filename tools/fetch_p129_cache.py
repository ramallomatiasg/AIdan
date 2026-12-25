"""P129 — baja las velas diarias públicas del préstamo de USDT en Bitfinex (fUST). Solo imprime cantidad y fechas."""
import datetime as dt
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
C = os.path.join(ROOT, '.cache_p129')
KEYS = {'fust_a30_p2_p30': 'trade:1D:fUST:a30:p2:p30', 'fust_p30': 'trade:1D:fUST:p30',
        'fusd_a30_p2_p30': 'trade:1D:fUSD:a30:p2:p30', 'ustusd': 'trade:1D:tUSTUSD'}


def get(name_key):
    name, key = name_key
    url = f'https://api-pub.bitfinex.com/v2/candles/{key}/hist?limit=10000&sort=1'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    d = json.load(urllib.request.urlopen(req, timeout=40))
    json.dump(d, open(os.path.join(C, name + '.json'), 'w'))
    f = lambda x: dt.datetime.fromtimestamp(x[0] / 1000, dt.timezone.utc).date()
    return f'{name}: {len(d)} velas {f(d[0])} -> {f(d[-1])}' if d else f'{name}: vacío'


if __name__ == '__main__':
    os.makedirs(C, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        print('\n'.join(ex.map(get, KEYS.items())))
