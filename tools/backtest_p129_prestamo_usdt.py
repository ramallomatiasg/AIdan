"""P129 — prestar USDT en el funding de Bitfinex contra la letra a 3 meses.

Criterio declarado antes de medir: docs/p129_prestamo_usdt_criterio.md (8a31d35).
Read-only: sin MT5, no toca la DB. Datos: tools/fetch_p129_cache.py y .cache_p50/dtb3.json.

  python tools/backtest_p129_prestamo_usdt.py              # 2019-2022
  python tools/backtest_p129_prestamo_usdt.py --reserved   # 2023 -> 24-dic-2026, solo si pasó
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p80_prestamo_bitfinex import tbill  # noqa: E402
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

C = os.path.join(ROOT, '.cache_p129')
CAP, BOOT, BLK, SEED = 0.003, 5000, 30, 20261225


def candles(name):
    d = json.load(open(os.path.join(C, name + '.json')))
    return {dt.datetime.fromtimestamp(x[0] / 1000, dt.timezone.utc).date(): float(x[2]) for x in d}


def series(rate, px, days, util, fee, carry, tb):
    """Devuelve (retorno log, premio log) por día. px=None: moneda que vale siempre 1 dólar."""
    pre = sorted(d for d in rate if d < days[0])
    last = rate[pre[-1]] if pre else 0.0
    prev = 1.0
    if px:
        prev = px[max(d for d in px if d < days[0])]
    y, p = [], []
    for d in days:
        r = rate.get(d)
        if r is None:
            r = last if carry else 0.0
        else:
            last = r
        g = np.log1p(min(r, CAP) * util * (1 - fee))
        if px:
            q = px.get(d, prev)
            g += np.log(q / prev)
            prev = q
        y.append(g)
        p.append(g - np.log1p(tb(d) / 365 + 0.01 / 365))
    return np.array(y), np.array(p)


def monthly(days, x):
    m = {}
    for d, v in zip(days, x):
        m[(d.year, d.month)] = m.get((d.year, d.month), 0.0) + v
    return np.array([m[k] for k in sorted(m)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p129_prestamo_usdt_resultado.json')
    guard(a.reserved, out)
    lo, hi = (dt.date(2023, 1, 1), dt.date(2026, 12, 24)) if a.reserved else (dt.date(2019, 1, 1), dt.date(2022, 12, 31))
    days = [lo + dt.timedelta(days=i) for i in range((hi - lo).days + 1)]
    ust, usd, px, tb = candles('fust_a30_p2_p30'), candles('fusd_a30_p2_p30'), candles('ustusd'), tbill()
    y, p = series(ust, px, days, 1.0, .15, True, tb)
    _, pp = series(ust, px, days, .70, .18, False, tb)
    _, pn = series(ust, None, days, 1.0, .15, True, tb)
    yu, pu = series(usd, None, days, 1.0, .15, True, tb)
    n, h = len(p), len(p) // 2
    ann = lambda x: float(np.mean(x) * 365)
    rng = np.random.default_rng(SEED)
    nb = -(-n // BLK)
    st = rng.integers(0, n - BLK + 1, (BOOT, nb))
    ix = (st[:, :, None] + np.arange(BLK)).reshape(BOOT, -1)[:, :n]
    ci = [float(q) for q in np.percentile(p[ix].mean(1) * 365, [2.5, 97.5])]
    ci_u = [float(q) for q in np.percentile((y - yu)[ix].mean(1) * 365, [2.5, 97.5])]
    mp = float((monthly(days, p) > 0).mean())
    corr = float(np.corrcoef(monthly(days, y), monthly(days, yu))[0, 1])
    # correlación de las tasas solas (sin el precio de USDT)
    yr, _ = series(ust, None, days, 1.0, .15, True, tb)
    corr_r = float(np.corrcoef(monthly(days, yr), monthly(days, yu))[0, 1])
    eq = np.exp(np.cumsum(y))
    dd = float((eq / np.maximum.accumulate(np.r_[1, eq])[1:] - 1).min())
    pxs = [(px[d], d) for d in days if d in px]
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P129 préstamo USDT {tag}: {n} días, sin vela {sum(d not in ust for d in days)}, con tope {sum(ust.get(d, 0) > CAP for d in days)}')
    print(f'  rinde {ann(y):+.2%}/año · premio {ann(p):+.2%}  CI95 [{ci[0]:+.2%}, {ci[1]:+.2%}]  mitades {ann(p[:h]):+.2%} / '
          f'{ann(p[h:]):+.2%}  pesimista {ann(pp):+.2%}  meses>0 {mp:.0%}  caída máx {dd:.2%}')
    print(f'  sin el precio de USDT: premio {ann(pn):+.2%} · prestar USD: rinde {ann(yu):+.2%}, premio {ann(pu):+.2%} · '
          f'USDT-USD {ann(y - yu):+.2%} CI [{ci_u[0]:+.2%}, {ci_u[1]:+.2%}]')
    print(f'  corr mensual con fUSD {corr:+.2f} (tasas solas {corr_r:+.2f}) · USDT mín {min(pxs)[0]:.4f} ({min(pxs)[1]}) máx {max(pxs)[0]:.4f}')
    for yy in sorted({d.year for d in days}):
        k = np.array([d.year == yy for d in days])
        print(f'    {yy}: USDT {ann(y[k]):+.1%} premio {ann(p[k]):+.1%} · USD {ann(yu[k]):+.1%}')
    crit = {'1_premio>0': ann(p) > 0, '2_CI_inf>0': ci[0] > 0}
    if not a.reserved:
        crit.update({'3_dos_mitades>0': ann(p[:h]) > 0 and ann(p[h:]) > 0, '4_pesimista>0': ann(pp) > 0, '5_meses>=60%': mp >= .6})
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P129 {tag}: {"PASA" if ok else "NO PASA"}')
    if a.reserved:
        print(f'  pieza nueva (rinde más que USD o corr<0,5): {ann(y) > ann(yu) or corr < .5}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(dias=n, rinde=ann(y), premio=ann(p), ci=ci, mitades=[ann(p[:h]), ann(p[h:])], pesimista=ann(pp),
                   meses_pos=mp, caida=dd, rinde_usd=ann(yu), dif_usd_ci=ci_u, corr_usd=corr, corr_tasas=corr_r,
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p129_prestamo_usdt_criterio.md (8a31d35)'), open(path, 'w'), indent=1)


if __name__ == '__main__':
    main()
