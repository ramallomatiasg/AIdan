"""Baja velas M15 de los perpetuos BTCUSDT/ETHUSDT de Binance (data.binance.vision, archivos mensuales públicos) para P125.
Read-only respecto de AIdan: sin MT5, no toca la DB. Escribe .cache_p125/{SYM}.npz (t ms, o, h, l, c).
  python tools/fetch_p125_cache.py
"""
import csv
import io
import os
import urllib.request
import zipfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://data.binance.vision/data/futures/um/monthly/klines/{s}/15m/{s}-15m-{y}-{m:02d}.zip'


def months():
    y, m = 2020, 12
    while (y, m) <= (2026, 11):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


if __name__ == '__main__':
    d = os.path.join(ROOT, '.cache_p125')
    os.makedirs(d, exist_ok=True)
    for s in ('BTCUSDT', 'ETHUSDT'):
        rows = []
        for y, m in months():
            raw = urllib.request.urlopen(URL.format(s=s, y=y, m=m), timeout=60).read()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                txt = z.read(z.namelist()[0]).decode()
            for r in csv.reader(io.StringIO(txt)):
                if r and r[0].isdigit():
                    rows.append([int(r[0])] + [float(x) for x in r[1:5]])
        a = np.array(sorted({r[0]: r for r in rows}.values()))
        np.savez(os.path.join(d, f'{s}.npz'), t=a[:, 0].astype(np.int64), o=a[:, 1], h=a[:, 2], l=a[:, 3], c=a[:, 4])
        print(s, len(a), 'velas', a[0, 0], a[-1, 0])
