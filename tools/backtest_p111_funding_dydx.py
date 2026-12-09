"""P111 — carry de funding de P15 con el funding de dYdX v4, reglas congeladas.

Criterio declarado antes de medir: docs/p111_funding_dydx_criterio.md (0b92b83).
Read-only: sin MT5, no toca la DB. Datos públicos del indexer de dYdX a .cache_p111/; spot = cache de Binance de P15.

  python tools/backtest_p111_funding_dydx.py              # descubrimiento -> 31-dic-2024
  python tools/backtest_p111_funding_dydx.py --reserved   # 2025-01-01 -> 30-nov-2026, solo si pasó
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import backtest_p15_funding as p15  # noqa: E402
from backtest_p93_ebp_sp500 import guard  # noqa: E402

ROOT = p15.ROOT
CACHE = os.path.join(ROOT, '.cache_p111')
SYMS = ['BTC', 'ETH', 'SOL', 'BNB', 'XRP', 'DOGE', 'ADA', 'AVAX', 'LINK', 'LTC']
API = 'https://indexer.dydx.trade/v4'
UTC = dt.timezone.utc
D_END = int(dt.datetime(2025, 1, 1, tzinfo=UTC).timestamp() * 1000)
R_END = int(dt.datetime(2026, 12, 1, tzinfo=UTC).timestamp() * 1000)
SEED = 20261208
RT = 0.0043


def _get(url):
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if k == 4:
                return None
            time.sleep(2 + 2 * k)


def ms(iso):
    return int(dt.datetime.fromisoformat(iso.replace('Z', '+00:00')).timestamp() * 1000)


def fetch(sym):
    tk = f'{sym}-USD'
    fund, end = {}, None
    while True:
        u = f'{API}/historicalFunding/{tk}?limit=100' + (f'&effectiveBeforeOrAt={end}' if end else '')
        j = _get(u)
        if not j or not j.get('historicalFunding'):
            break
        rows = j['historicalFunding']
        for x in rows:
            fund[ms(x['effectiveAt'])] = float(x['rate'])
        old = rows[-1]['effectiveAt']
        if old == end or len(rows) < 2:
            break
        end = old
    candles, end = {}, None
    while True:
        u = f'{API}/candles/perpetualMarkets/{tk}?resolution=4HOURS&limit=100' + (f'&toISO={end}' if end else '')
        j = _get(u)
        if not j or not j.get('candles'):
            break
        rows = j['candles']
        for x in rows:
            t = ms(x['startedAt'])
            if t % p15.P8H == 0:
                candles[t] = float(x['open'])
        old = rows[-1]['startedAt']
        if old == end:
            break
        end = old
    return fund, candles


def load(sym):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f'{sym}.json')
    if os.path.exists(p):
        return json.load(open(p))
    f, c = fetch(sym)
    d = dict(hourly=sorted(f.items()), perp=sorted(c.items()))
    json.dump(d, open(p, 'w'))
    return d


def to8h(hourly):
    """funding de 8 h en la marca B = suma de las tasas horarias en (B-8h, B]."""
    acc = {}
    for t, r in hourly:
        b = -(-t // p15.P8H) * p15.P8H            # techo a la marca de 8 h
        acc[b] = acc.get(b, 0.0) + r
    return sorted(acc.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p111_funding_dydx_resultado.json')
    guard(a.reserved, out)
    p15.RT_COST = RT
    t_lo, t_hi = (D_END, R_END) if a.reserved else (0, D_END)
    data, bin_ = {}, {}
    for s in SYMS:
        d = load(s)
        raw = json.load(open(os.path.join(p15.CACHE, f'{s}.json')))
        if not d['hourly'] or not d['perp']:
            print(f'  {s}: no existe en dYdX / sin datos -> excluida')
            continue
        f8 = to8h(d['hourly'])
        t0 = max(f8[0][0], d['perp'][0][0], raw['spot'][0][0])
        if D_END - t0 < 365 * 86400 * 1000:
            print(f'  {s}: < 12 meses de historia en descubrimiento -> excluida')
            continue
        data[s] = dict(funding=[x for x in f8 if x[0] >= t0], spot=[x for x in raw['spot'] if x[0] >= t0],
                       perp=[x for x in d['perp'] if x[0] >= t0])
        bin_[s] = dict(funding=[x for x in raw['funding'] if x[0] >= t0], spot=data[s]['spot'],
                       perp=[x for x in raw['perp'] if x[0] >= t0])
        print(f"  {s}: dYdX desde {dt.datetime.fromtimestamp(t0 / 1000, UTC):%Y-%m-%d}  ({len(d['hourly'])} horas de funding)")
    if len(data) < 3:
        print('  >>> sin veredicto: menos de 3 monedas con datos')
        return
    t0 = min(min(d['funding'][0][0], d['perp'][0][0], d['spot'][0][0]) for d in data.values())
    grid = np.arange(t0 - t0 % p15.P8H, R_END, p15.P8H, dtype=np.int64).tolist()
    rs = {}
    for s, d in data.items():
        rs[s] = p15.simulate(d, grid)[0]
    M = np.array(list(rs.values()))
    gi_all = np.array(grid[:-1])
    idx = (gi_all >= t_lo) & (gi_all < t_hi)
    port_full = M.mean(axis=0)
    port = port_full[idx]
    n = port.size
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    ann = float(port.mean() * p15.PER_YEAR)
    bs = p15.block_boot(port, np.random.default_rng(SEED)) * p15.PER_YEAR
    lo, hi = float(bs[int(.025 * p15.BOOT)]), float(bs[int(.975 * p15.BOOT)])
    h = n // 2
    h1, h2 = float(port[:h].mean() * p15.PER_YEAR), float(port[h:].mean() * p15.PER_YEAR)
    eq = np.cumprod(1 + port)
    dd = float(np.max(1 - eq / np.maximum.accumulate(eq)))
    gi = gi_all[idx]
    hr = p15.hurdle(int(gi[0]), int(gi[-1]))
    pos = {s: float(rs[s][idx].sum()) for s in rs}
    npos = sum(1 for v in pos.values() if v > 0)
    print(f'\n== P111 {tag}: {n} ranuras de 8 h ({dt.datetime.fromtimestamp(gi[0] / 1000, UTC):%Y-%m-%d} -> '
          f'{dt.datetime.fromtimestamp(gi[-1] / 1000, UTC):%Y-%m-%d}), {len(data)} monedas')
    print('  por moneda (neto sobre capital): ' + '  '.join(f'{s} {v:+.1%}' for s, v in pos.items()))
    print(f'  CARTERA dYdX: {ann:+.2%}/año  CI95 [{lo:+.2%}, {hi:+.2%}]  mitades {h1:+.2%} / {h2:+.2%}  caída máx {dd:.2%}  '
          f'monedas>0 {npos}/{len(pos)}  tasa libre media {hr:.2%}')
    # descriptivo: Binance (spot y perp de Binance, funding de Binance) en la misma ventana
    bgrid = [g for g in grid if g < p15.END_MS]
    pb = np.mean([p15.simulate(bin_[s], bgrid)[0] for s in data], axis=0)
    m = pb.size
    sel = idx[:m]
    k = (sel.sum() // 3) * 3
    dB = np.add.reduceat(port_full[:m][sel][:k], np.arange(0, k, 3))
    dN = np.add.reduceat(pb[sel][:k], np.arange(0, k, 3))
    print(f'  Binance misma ventana: {pb[sel].mean() * p15.PER_YEAR:+.2%}/año  corr diaria dYdX-Binance {np.corrcoef(dB, dN)[0, 1]:+.2f}')
    if a.reserved:
        crit = {'1_anual>tasa_libre': ann > hr, '2_CI_inf>0': lo > 0, '4_caida_max<10%': dd < 0.10}
    else:
        crit = {'1_anual>tasa_libre': ann > hr, '2_CI_inf>0': lo > 0, '3_dos_mitades>0': h1 > 0 and h2 > 0,
                '4_caida_max<10%': dd < 0.10, '5_>=60%_monedas>0': npos >= 0.6 * len(pos)}
    for k_, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k_}")
    ok = bool(all(crit.values()))
    print(f'  >>> P111 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(ranuras=int(n), monedas=list(data), anual=ann, ci=[lo, hi], mitades=[h1, h2], caida_max=dd,
                   monedas_pos=npos, tasa_libre=float(hr), criterios={k_: bool(v) for k_, v in crit.items()}, PASA=ok,
                   criterio='docs/p111_funding_dydx_criterio.md (0b92b83)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
