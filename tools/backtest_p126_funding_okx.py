"""
backtest_p126_funding_okx.py — P126: el carry de funding de P15 con datos de OKX, reglas congeladas (BTC/ETH/SOL).

READ-ONLY respecto de AIdan: sin MT5, no toca la DB. Baja datos PÚBLICOS de OKX (sin cuenta) a `.cache_p126/`.
Criterio declarado ANTES de medir: docs/p126_funding_okx_criterio.md (75b9019). El simulador se IMPORTA de P15.

    python tools/backtest_p126_funding_okx.py              # descubrimiento
    python tools/backtest_p126_funding_okx.py --reserved   # reserva, solo si pasó
"""
import argparse
import datetime as dt
import io
import json
import os
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import backtest_p15_funding as p15  # noqa: E402
from backtest_p74_funding_bybit import run_port  # noqa: E402

ROOT = p15.ROOT
CACHE = os.path.join(ROOT, '.cache_p126')
SYMS = ['BTC', 'ETH', 'SOL']
SEED = 20261223
OUT = os.path.join(ROOT, 'docs', 'p126_funding_okx_resultado.json')
API = 'https://www.okx.com/api/v5'


def ms(y, m, d=1):
    return int(dt.datetime(y, m, d, tzinfo=dt.timezone.utc).timestamp() * 1000)


T0, MID, T1 = ms(2022, 1), ms(2024, 6, 15), ms(2026, 11, 30)


def _raw(url):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}),
                                        timeout=30) as r:
                return r.read()
        except Exception:
            if k == 5:
                raise
            time.sleep(1.5 + 2 * k)


def _get(url):
    j = json.loads(_raw(url))
    if j.get('code') != '0':
        raise RuntimeError(j)
    time.sleep(0.35)
    return j['data']


def fetch_funding(sym):
    urls = {}
    for y in range(2022, 2027):
        for a, b in ((1, 6), (7, 12)):
            for d in _get(f'{API}/public/market-data-history?module=3&instType=SWAP&instFamilyList={sym}-USDT'
                          f'&dateAggrType=monthly&begin={ms(y, a)}&end={ms(y, b)}'):
                for k in d['details']:
                    for x in k['groupDetails']:
                        urls[x['filename']] = x['url']
    out = {}
    for u in urls.values():
        z = zipfile.ZipFile(io.BytesIO(_raw(u)))
        for ln in z.read(z.namelist()[0]).decode().splitlines()[1:]:
            name, rate, t = ln.split(',')
            if name == f'{sym}-USDT-SWAP':
                out[int(t)] = float(rate)
    return sorted(x for x in out.items() if T0 <= x[0] < T1)


def fetch_8h_open(inst):
    out, after = {}, T1
    while after > T0:
        r = _get(f'{API}/market/history-candles?instId={inst}&bar=4H&limit=300&after={after}')
        if not r:
            break
        for x in r:
            t = int(x[0])
            if t % p15.P8H == 0 and T0 <= t < T1:
                out[t] = float(x[1])
        after = min(int(x[0]) for x in r)
    return sorted(out.items())


def load():
    os.makedirs(CACHE, exist_ok=True)
    miss = [s for s in SYMS if not os.path.exists(os.path.join(CACHE, f'{s}.json'))]
    if miss:
        with ThreadPoolExecutor(6) as ex:
            f = {s: (ex.submit(fetch_funding, s), ex.submit(fetch_8h_open, f'{s}-USDT'),
                     ex.submit(fetch_8h_open, f'{s}-USDT-SWAP')) for s in miss}
            for s, (a, b, c) in f.items():
                json.dump(dict(funding=a.result(), spot=b.result(), perp=c.result()),
                          open(os.path.join(CACHE, f'{s}.json'), 'w'))
    return {s: json.load(open(os.path.join(CACHE, f'{s}.json'))) for s in SYMS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    if a.reserved:
        prev = json.load(open(OUT)) if os.path.exists(OUT) else {}
        if not prev.get('PASA'):
            sys.exit('El descubrimiento NO pasó (o no se corrió): la reserva no se mira.')
    lo_t, hi_t = (MID, T1) if a.reserved else (T0, MID)
    data = load()
    exp = (T1 - T0) // p15.P8H
    for s, d in data.items():
        print(f'  {s}: cobertura funding {len(d["funding"]) / exp:.1%} spot {len(d["spot"]) / exp:.1%} '
              f'perp {len(d["perp"]) / exp:.1%} (de {exp} períodos de 8 h)')
    # la reserva puede usar los 7 días previos de funding para la primera señal
    cut = {s: {k: [x for x in v if lo_t - (p15.WINDOW_MS + p15.P8H) * (k == 'funding') <= x[0] < hi_t]
               for k, v in d.items()} for s, d in data.items()}
    grid = np.arange(lo_t - lo_t % p15.P8H, hi_t, p15.P8H, dtype=np.int64).tolist()
    port, port_all, per = run_port(cut, grid)
    for s, v in per.items():
        c = v['comp']
        print(f"  {s:4s} neto {v['total']:+.2%} del capital ({v['annual']:+.2%}/año)  funding {c['funding']:+.3f} "
              f"base {c['base']:+.3f} costo {c['cost']:.3f}  entradas {c['trades']} rebal {c['rebal']}  "
              f"| siempre adentro {v['always_in']:+.2%}")
    eq = np.cumprod(1 + port)
    dd = float(np.max(1 - eq / np.maximum.accumulate(eq)))
    ann = float(port.mean() * p15.PER_YEAR)
    bs = p15.block_boot(port, np.random.default_rng(SEED)) * p15.PER_YEAR
    lo, hi = float(bs[int(.025 * p15.BOOT)]), float(bs[int(.975 * p15.BOOT)])
    h = port.size // 2
    h1, h2 = float(port[:h].mean() * p15.PER_YEAR), float(port[h:].mean() * p15.PER_YEAR)
    hr = p15.hurdle(grid[0], grid[-1])
    pos = sum(1 for v in per.values() if v['total'] > 0)
    years = {}
    for k in range(port.size):
        years.setdefault(dt.datetime.fromtimestamp(grid[k] / 1000, dt.timezone.utc).year, []).append(port[k])
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f"\n  CARTERA OKX {tag}: {ann:+.2%}/año  CI95 [{lo:+.2%}, {hi:+.2%}]  mitades {h1:+.2%} / {h2:+.2%}  "
          f"caída máx {dd:.2%}  monedas>0 {pos}/3  tasa libre media {hr:.2%}")
    print('  por año: ' + '  '.join(f'{y} {np.mean(v) * p15.PER_YEAR:+.1%}' for y, v in sorted(years.items())))
    print(f"  siempre adentro (desc.): {port_all.mean() * p15.PER_YEAR:+.2%}/año")
    end_b = min(hi_t, p15.END_MS)
    bin_ = {s: {k: [x for x in v if lo_t - (p15.WINDOW_MS + p15.P8H) * (k == 'funding') <= x[0] < end_b]
                for k, v in json.load(open(os.path.join(p15.CACHE, f'{s}.json'))).items()} for s in SYMS}
    pb, _, perb = run_port(bin_, [t for t in grid if t < end_b])
    n = min(pb.size, port.size) // 3 * 3
    corr = float(np.corrcoef(port[:n].reshape(-1, 3).sum(1), pb[:n].reshape(-1, 3).sum(1))[0, 1])
    print(f"  Binance misma ventana: {pb.mean() * p15.PER_YEAR:+.2%}/año  corr diaria {corr:+.2f}")
    crit = {'1_anual>tasa_libre_media': ann > hr, '2_CI_inf>0': lo > 0, '3_dos_mitades>0': h1 > 0 and h2 > 0,
            '4_caida_max<10%': dd < 0.10, '5_>=2/3_monedas>0': pos >= 2}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '125'}
    ok = bool(all(crit.values()))
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    print(f"  >>> P126 {tag}: {'PASA' if ok else 'NO PASA'}")
    path = OUT.replace('.json', '_reserva.json') if a.reserved else OUT
    json.dump(dict(por_moneda=per, annual=ann, ci=[lo, hi], halves=[h1, h2], max_dd=dd, hurdle=hr, pos=pos,
                   por_anio={y: float(np.mean(v) * p15.PER_YEAR) for y, v in years.items()},
                   binance_misma_ventana=float(pb.mean() * p15.PER_YEAR), corr_binance=corr,
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p126_funding_okx_criterio.md (75b9019)'), open(path, 'w'), indent=1, default=float)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
