"""Baja los datos de P96-P98 a .cache_p96/.cache_p97/.cache_p98 (Yahoo ajustado, FRED, FINRA). Solo descarga."""
import os, sys, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from fetch_p82_p84_cache import ROOT, yahoo, fred, show

FINRA = 'https://www.finra.org/sites/default/files/2021-03/margin-statistics.xlsx'


def finra(folder):
    p = os.path.join(ROOT, folder, 'margin-statistics.xlsx')
    if not os.path.exists(p):
        req = urllib.request.Request(FINRA, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as r:
            open(p, 'wb').write(r.read())
    return p


if __name__ == '__main__':
    show('P96 GLD', yahoo('GLD', '.cache_p96'))
    show('P96 DFII10', fred('DFII10', '.cache_p96'))
    for s in ['IWM', 'SPY']:
        show('P97 ' + s, yahoo(s, '.cache_p97'))
    show('P98 SPY', yahoo('SPY', '.cache_p98'))
    try:
        print('P98 FINRA', os.path.getsize(finra('.cache_p98')), 'bytes')
    except Exception as e:
        print('P98 FINRA falló:', e)
