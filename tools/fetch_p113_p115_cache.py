"""Baja el cache de P113 (FINRA short interest + Yahoo S&P 500 actual), P114 (SVXY, ^VIX, ^VIX3M) y P115 (CWB, SPY, IEF).
Read-only respecto de AIdan: sin MT5, no toca la DB. Solo escribe en .cache_p113/ .cache_p114/ .cache_p115/.
  python tools/fetch_p113_p115_cache.py p113|p113rest|p114|p115
"""
import json
import os
import re
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, UA, yahoo  # noqa: E402

FINRA = 'https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest'


def sp500_tickers():
    r = requests.get('https://en.wikipedia.org/w/api.php', params={'action': 'parse', 'page': 'List of S&P 500 companies',
                     'prop': 'wikitext', 'format': 'json'}, headers=UA, timeout=60)
    t = r.json()['parse']['wikitext']['*']
    t = t[:t.find('Selected changes')] if 'Selected changes' in t else t
    return sorted(set(re.findall(r'\{\{(?:NyseSymbol|NasdaqSymbol|nyse|nasdaq|NYSE|NASDAQ)\|([A-Z.]+)\}\}', t)))


def finra(sym, d):
    r = requests.post(FINRA, json={'limit': 5000, 'fields': ['settlementDate', 'currentShortPositionQuantity',
                                                             'averageDailyVolumeQuantity'],
                                   'compareFilters': [{'compareType': 'EQUAL', 'fieldName': 'symbolCode', 'fieldValue': sym}]},
                      headers={**UA, 'Accept': 'application/json'}, timeout=60)
    r.raise_for_status()
    rows = r.json() if r.text else []
    out = {x['settlementDate']: [x['currentShortPositionQuantity'], x['averageDailyVolumeQuantity']] for x in rows}
    json.dump(out, open(os.path.join(d, f'si_{sym}.json'), 'w'))
    return len(out)


if __name__ == '__main__':
    which = sys.argv[1]
    d = os.path.join(ROOT, f'.cache_{which}')
    os.makedirs(d, exist_ok=True)
    if which == 'p113':
        tk = sp500_tickers()
        open(os.path.join(d, 'tickers.txt'), 'w').write('\n'.join(tk))
        print('tickers', len(tk))
        yahoo('SPY', d)
        for s in tk:
            try:
                n = finra(s, d)
                yahoo(s.replace('.', '-'), d)
                print(s, 'si', n)
            except Exception as e:  # noqa: BLE001
                print(s, 'ERROR', e)
            time.sleep(0.3)
    elif which == 'p113rest':  # completa en paralelo lo que falte (mismo contenido)
        from concurrent.futures import ThreadPoolExecutor
        tk = open(os.path.join(d.replace('p113rest', 'p113'), 'tickers.txt')).read().split()
        d = d.replace('p113rest', 'p113')

        def one(s):
            for _ in range(3):
                try:
                    if not os.path.exists(os.path.join(d, f'si_{s}.json')):
                        finra(s, d)
                    if not os.path.exists(os.path.join(d, f"{s.replace('.', '-')}.json")):
                        yahoo(s.replace('.', '-'), d)
                    return
                except Exception as e:  # noqa: BLE001
                    print(s, 'ERROR', e, flush=True)
                    time.sleep(3)
        with ThreadPoolExecutor(6) as ex:
            list(ex.map(one, tk))
    elif which == 'p114':
        for t in ('SVXY', '^VIX', '^VIX3M', 'SPY'):
            yahoo(t, d)
    elif which == 'p115':
        for t in ('CWB', 'SPY', 'IEF'):
            yahoo(t, d)
