"""Baja el cache de P137 (SPY diario), P138 (GVZ, OVX, VIX, GLD, USO, SPY) y P139 (JAAA, SPY, HYG, IEF, BIL).
Read-only respecto de AIdan: sin MT5, no toca la DB. Solo imprime cobertura, ningún retorno.
  python tools/fetch_p137_p139_cache.py p137|p138|p139
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, yahoo  # noqa: E402

TK = {'p137': ('SPY',), 'p138': ('^GVZ', '^OVX', '^VIX', 'GLD', 'USO', 'SPY'), 'p139': ('JAAA', 'SPY', 'HYG', 'IEF', 'BIL')}

if __name__ == '__main__':
    d = os.path.join(ROOT, f'.cache_{sys.argv[1]}')
    os.makedirs(d, exist_ok=True)
    for t in TK[sys.argv[1]]:
        yahoo(t, d)
