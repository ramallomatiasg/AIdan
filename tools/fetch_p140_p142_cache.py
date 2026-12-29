"""Baja el cache de P140 (IWD, IWF, IWN, IWO, SPY), P141 (TIP, IEF, DBC, SPY) y P142 (tasas públicas fBTC/fETH de Bitfinex).
Read-only respecto de AIdan: sin MT5, no toca la DB. Solo imprime cobertura, ningún retorno.
  python tools/fetch_p140_p142_cache.py p140|p141|p142
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import fetch_p129_cache as bfx  # noqa: E402
from fetch_p102_p104_cache import ROOT, yahoo  # noqa: E402

TK = {'p140': ('IWD', 'IWF', 'IWN', 'IWO', 'SPY'), 'p141': ('TIP', 'IEF', 'DBC', 'SPY')}

if __name__ == '__main__':
    d = os.path.join(ROOT, f'.cache_{sys.argv[1]}')
    os.makedirs(d, exist_ok=True)
    if sys.argv[1] == 'p142':
        bfx.C = d
        for c in ('BTC', 'ETH'):
            for k in ('p2', 'a30:p2:p30'):
                print(bfx.get((f'f{c.lower()}_{k.replace(":", "_")}', f'trade:1D:f{c}:{k}')))
    else:
        for t in TK[sys.argv[1]]:
            yahoo(t, d)
