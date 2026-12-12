"""Baja el cache de P120 (BIZD, SPY, HYG) y P122 (MBB, SPY, IEF). Read-only respecto de AIdan: sin MT5, no toca la DB.
  python tools/fetch_p120_p122_cache.py p120|p122
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, yahoo  # noqa: E402

TK = {'p120': ('BIZD', 'SPY', 'HYG'), 'p122': ('MBB', 'SPY', 'IEF')}

if __name__ == '__main__':
    which = sys.argv[1]
    d = os.path.join(ROOT, f'.cache_{which}')
    os.makedirs(d, exist_ok=True)
    for t in TK[which]:
        yahoo(t, d)
