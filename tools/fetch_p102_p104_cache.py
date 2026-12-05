"""Baja el cache de P102 (FRED WALCL/WTREGEN/RRPONTSYD + Yahoo BTC-USD) y P103 (Yahoo S&P 100 con dividendos).
Read-only respecto de AIdan: sin MT5, no toca la DB. Solo escribe en .cache_p102/ y .cache_p103/.
  python tools/fetch_p102_p104_cache.py p102
  python tools/fetch_p102_p104_cache.py p103
"""
import json
import os
import sys
import time

import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}


def fred(series, d):
    r = requests.get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}', headers=UA, timeout=60)
    r.raise_for_status()
    out = {}
    for line in r.text.splitlines()[1:]:
        k, v = line.split(',')
        if v not in ('.', ''):
            out[k] = float(v)
    json.dump(out, open(os.path.join(d, f'{series}.json'), 'w'))
    ks = sorted(out)
    print(series, len(ks), ks[0], ks[-1])


def yahoo(ticker, d, divs=False):
    r = requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}',
                     params={'period1': 0, 'period2': int(time.time()), 'interval': '1d',
                             'events': 'div' if divs else ''}, headers=UA, timeout=60)
    r.raise_for_status()
    res = r.json()['chart']['result'][0]
    ts = res['timestamp']
    adj = res['indicators'].get('adjclose', [{}])[0].get('adjclose') or res['indicators']['quote'][0]['close']
    px = {time.strftime('%Y-%m-%d', time.gmtime(t)): a for t, a in zip(ts, adj) if a}
    json.dump(px, open(os.path.join(d, f'{ticker}.json'), 'w'))
    if divs:
        dv = {time.strftime('%Y-%m-%d', time.gmtime(int(k))): v['amount']
              for k, v in res.get('events', {}).get('dividends', {}).items()}
        json.dump(dv, open(os.path.join(d, f'{ticker}_div.json'), 'w'))
    ks = sorted(px)
    print(ticker, len(ks), ks[0], ks[-1], f'divs={len(dv)}' if divs else '')


if __name__ == '__main__':
    which = sys.argv[1]
    d = os.path.join(ROOT, f'.cache_{which}')
    os.makedirs(d, exist_ok=True)
    if which == 'p102':
        for s in ('WALCL', 'WTREGEN', 'RRPONTSYD'):
            fred(s, d)
        yahoo('BTC-USD', d)
    elif which == 'p103':
        for t in open(os.path.join(d, 'tickers.txt')).read().split():
            try:
                yahoo(t, d, divs=True)
            except Exception as e:  # noqa: BLE001
                print(t, 'ERROR', e)
            time.sleep(0.4)
