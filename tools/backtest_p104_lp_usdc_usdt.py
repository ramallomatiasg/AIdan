"""P104 — LP en el pool USDC/USDT 0,01% de Uniswap v3 (comisiones de DefiLlama, valor al mínimo de las dos monedas)
contra la letra, neto de gas con USD 1.000.

Criterio declarado antes de medir: docs/p104_lp_usdc_usdt_criterio.md (768aeae).
Read-only: sin MT5, no toca la DB. Datos: .cache_p104/ (DefiLlama + Yahoo), .cache_p50/dtb3.json.

  python tools/backtest_p104_lp_usdc_usdt.py              # hasta dic-2024
  python tools/backtest_p104_lp_usdc_usdt.py --reserved   # 2025-01 -> 2026-11, solo si pasó
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p89_sentimiento_michigan import step, mdd  # noqa: E402
from backtest_p93_ebp_sp500 import ROOT, DTB3, guard  # noqa: E402

GAS = {'eth_001': 40 / 1000, 'arb_001': 1 / 1000}
BOOT, SEED, BLK = 5000, 20261204, 30


def series(name, per):
    c = os.path.join(ROOT, '.cache_p104')
    ch = {r['timestamp'][:10]: r['apyBase'] for r in json.load(open(os.path.join(c, f'{name}.json')))
          if r.get('apyBase') is not None}
    pu, pt = (json.load(open(os.path.join(c, f'{t}.json'))) for t in ('USDC-USD', 'USDT-USD'))
    tb = step(DTB3, 0.01)
    days = [d for d in sorted(ch) if per[0] <= d <= per[1]]
    lp, t, ds = [], [], []
    for d0, d1 in zip(days[:-1], days[1:]):
        if (dt.date.fromisoformat(d1) - dt.date.fromisoformat(d0)).days != 1:
            continue
        if not all(k in p for k in (d0, d1) for p in (pu, pt)):
            continue
        m0, m1 = min(pu[d0], pt[d0]), min(pu[d1], pt[d1])
        lp.append((1 + ch[d1] / 100 / 365) * m1 / m0 - 1)
        t.append(tb(dt.date.fromisoformat(d1)) / 365)
        ds.append(d1)
    return np.array(lp), np.array(t), ds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p104_lp_usdc_usdt_resultado.json')
    guard(a.reserved, out)
    per = ('2025-01-01', '2026-11-30') if a.reserved else ('2000-01-01', '2024-12-31')
    rng = np.random.default_rng(SEED)
    res = {}
    for name in ('eth_001', 'arb_001'):
        lp, t, ds = series(name, per)
        x = lp - t
        n = x.size
        ex = float(x.mean() * 365 - GAS[name])
        h = n // 2
        halves = [float(x[:h].mean() * 365 - GAS[name]), float(x[h:].mean() * 365 - GAS[name])]
        nb, stt = int(np.ceil(n / BLK)), np.arange(0, n - BLK + 1)
        bs = np.sort([x[np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]].mean() * 365
                      - GAS[name] for _ in range(BOOT)])
        ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
        res[name] = dict(dias=n, periodo=[ds[0], ds[-1]], lp_anual=float(lp.mean() * 365), letra_anual=float(t.mean() * 365),
                         exceso_neto=ex, ci=list(ci), mitades=halves, caida=mdd(lp), peor_dia=float(lp.min()))
        print(f'== {name} {ds[0]} -> {ds[-1]} ({n} días): LP {lp.mean() * 365:+.2%}/año (comisiones+paridad) vs letra '
              f'{t.mean() * 365:+.2%}  exceso neto de gas {ex:+.2%}  CI95 [{ci[0]:+.2%}, {ci[1]:+.2%}]  mitades '
              f'{halves[0]:+.2%} / {halves[1]:+.2%}  caída máx {mdd(lp):+.2%}  peor día {lp.min():+.2%}')
        for y in sorted({d[:4] for d in ds}):
            mk = np.array([d[:4] == y for d in ds])
            print(f'    {y}: LP {lp[mk].mean() * 365:+.2%}  letra {t[mk].mean() * 365:+.2%}')
    e, r = res['eth_001'], res['arb_001']
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    if a.reserved:
        crit = {'1_eth_exceso>0': e['exceso_neto'] > 0, '2_eth_CI_inf>0': e['ci'][0] > 0, '4_arb_exceso>0': r['exceso_neto'] > 0}
    else:
        crit = {'1_eth_exceso>0': e['exceso_neto'] > 0, '2_eth_CI_inf>0': e['ci'][0] > 0,
                '3_eth_mitades>0': min(e['mitades']) > 0, '4_arb_exceso>0': r['exceso_neto'] > 0,
                '5_eth_caida>-5%': e['caida'] > -0.05}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P104 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(res, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p104_lp_usdc_usdt_criterio.md (768aeae)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
