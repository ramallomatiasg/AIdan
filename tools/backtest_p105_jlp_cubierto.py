"""P105 — alfa cubierto de JLP (Jupiter) contra SOL/ETH/BTC.

Criterio declarado antes de medir: docs/p105_jlp_contraparte_criterio.md (5202aae).
Read-only: sin MT5, no toca la DB. Datos: .cache_p105/.

  python tools/backtest_p105_jlp_cubierto.py              # 2023-12 -> 2024-12
  python tools/backtest_p105_jlp_cubierto.py --reserved   # 2025-01 -> 2026-11, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

WK_COST, FUND, BOOT, SEED, BLK = 0.0005, 0.10, 5000, 20261207, 14
C = os.path.join(ROOT, '.cache_p105')


def series(t):
    return json.load(open(os.path.join(C, f'{t}.json')))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p105_jlp_contraparte_resultado.json')
    guard(a.reserved, out)
    d = {t: series(t) for t in ('JLP', 'SOL-USD', 'ETH-USD', 'BTC-USD')}
    days = sorted(set.intersection(*[set(v) for v in d.values()]))
    ret = {t: {days[i]: d[t][days[i]] / d[t][days[i - 1]] - 1 for i in range(1, len(days))
               if (np.datetime64(days[i]) - np.datetime64(days[i - 1])).astype(int) == 1} for t in d}
    ok = sorted(set.intersection(*[set(v) for v in ret.values()]))
    disc = [k for k in ok if '2023-12-01' <= k <= '2024-12-31']
    per = [k for k in ok if '2025-01-01' <= k <= '2026-11-30'] if a.reserved else disc

    def mat(ks):
        return np.array([ret['JLP'][k] for k in ks]), np.column_stack([ret[t][k] for k in ks] for t in ()) if False else \
            np.column_stack([[ret[t][k] for k in ks] for t in ('SOL-USD', 'ETH-USD', 'BTC-USD')])
    yd, Xd = mat(disc)
    A = np.column_stack([np.ones(len(yd)), Xd])
    coef = np.linalg.lstsq(A, yd, rcond=None)[0]
    r2 = 1 - ((yd - A @ coef) ** 2).sum() / ((yd - yd.mean()) ** 2).sum()
    b = coef[1:]
    y, X = mat(per)
    hedged = y - X @ b
    n = len(hedged)
    wk = WK_COST / 7 * np.abs(b).sum()
    net = hedged - wk
    pes = net - FUND / 365 * np.abs(b).sum()
    h = n // 2
    rng = np.random.default_rng(SEED)
    nb, stt = int(np.ceil(n / BLK)), np.arange(0, n - BLK + 1)
    bs = np.sort([net[np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]].mean() * 365
                  for _ in range(BOOT)])
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    ann = lambda x: float(x.mean() * 365)
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P105 {tag}: {n} días ({per[0]} -> {per[-1]})  betas SOL/ETH/BTC {b.round(3)}  R² (descubrimiento) {r2:.2f}')
    print(f'  alfa cubierto bruto {ann(hedged):+.1%}/año  neto {ann(net):+.1%}  CI95 [{ci[0]:+.1%}, {ci[1]:+.1%}]  mitades '
          f'{ann(net[:h]):+.1%} / {ann(net[h:]):+.1%}  pesimista {ann(pes):+.1%}  JLP sin cubrir {ann(y):+.1%}')
    if a.reserved:
        crit = {'1_alfa_neto>0': ann(net) > 0, '2_CI_inf>0': ci[0] > 0, '4_pesimista>0': ann(pes) > 0}
    else:
        crit = {'1_alfa_neto>0': ann(net) > 0, '2_CI_inf>0': ci[0] > 0,
                '3_dos_mitades>0': ann(net[:h]) > 0 and ann(net[h:]) > 0, '4_pesimista>0': ann(pes) > 0,
                '5_R2>=0.5': r2 >= 0.5}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    okk = bool(all(crit.values()))
    print(f'  >>> P105 {tag}: {"PASA" if okk else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(dias=n, periodo=[per[0], per[-1]], betas=b.tolist(), r2=float(r2), bruto=ann(hedged), neto=ann(net),
                   ci=list(ci), mitades=[ann(net[:h]), ann(net[h:])], pesimista=ann(pes), jlp_sin_cubrir=ann(y),
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=okk,
                   criterio='docs/p105_jlp_contraparte_criterio.md (5202aae)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
