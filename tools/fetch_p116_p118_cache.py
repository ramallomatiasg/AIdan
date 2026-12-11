"""Baja el cache de P116 (PFF, LQD, SPY, IEF), P117 (BKLN, HYG, SPY, IEF) y P118 (USMV, SPLV, SPY).
Read-only respecto de AIdan: sin MT5, no toca la DB. Solo escribe en .cache_p116/ .cache_p117/ .cache_p118/.
  python tools/fetch_p116_p118_cache.py p116|p117|p118
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, yahoo  # noqa: E402

TK = {'p116': ('PFF', 'LQD', 'SPY', 'IEF'), 'p117': ('BKLN', 'HYG', 'SPY', 'IEF'), 'p118': ('USMV', 'SPLV', 'SPY')}

if __name__ == '__main__':
    which = sys.argv[1]
    d = os.path.join(ROOT, f'.cache_{which}')
    os.makedirs(d, exist_ok=True)
    for t in TK[which]:
        yahoo(t, d)
