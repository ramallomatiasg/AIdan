"""P102 — liquidez neta de la Fed (WALCL − TGA − RRP) subió en 4 semanas -> BTC la semana siguiente, si no letra.

Criterio declarado antes de medir: docs/p102_liquidez_fed_btc_criterio.md (accfe6e + enmienda 1 258edd4).
Read-only: sin MT5, no toca la DB. Datos: .cache_p102/ (FRED + Yahoo BTC-USD), .cache_p50/dtb3.json.

  python tools/backtest_p102_liquidez_fed_btc.py              # semanas ene-2015 -> dic-2021
  python tools/backtest_p102_liquidez_fed_btc.py --reserved   # ene-2022 -> nov-2026, solo si pasó
"""
import argparse
import bisect
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p89_sentimiento_michigan import step, strat, mdd  # noqa: E402
from backtest_p93_ebp_sp500 import ROOT, DTB3, guard  # noqa: E402

COST, PESS = 0.0010, 0.0020
BOOT, NRAND, SEED, BLK = 5000, 1000, 20261204, 4


def sh(x):
    return float(x.mean() / x.std(ddof=1) * np.sqrt(52))


def last_le(d, keys, day):
    i = bisect.bisect_right(keys, day) - 1
    return d[keys[i]] if i >= 0 else None


def build():
    c = os.path.join(ROOT, '.cache_p102')
    W, G, R = (json.load(open(os.path.join(c, f'{s}.json'))) for s in ('WALCL', 'WTREGEN', 'RRPONTSYD'))
    rk = sorted(R)
    L = {}
    for w in sorted(W):
        if w in G:
            rr = last_le(R, rk, w)
            L[w] = W[w] / 1000 - G[w] / 1000 - (rr or 0.0)
    wk = sorted(L)
    btc = json.load(open(os.path.join(c, 'BTC-USD.json')))
    tb = step(DTB3, 0.01)
    rows = {}
    for i in range(4, len(wk)):
        w = dt.date.fromisoformat(wk[i])
        if (w - dt.date.fromisoformat(wk[i - 4])).days != 28:
            continue
        f0 = (w + dt.timedelta(days=2)).isoformat()
        f1 = (w + dt.timedelta(days=9)).isoformat()
        if f0 not in btc or f1 not in btc:
            continue
        rows[f0] = dict(s=1 if L[wk[i]] > L[wk[i - 4]] else 0, r=btc[f1] / btc[f0] - 1,
                        t=tb(dt.date.fromisoformat(f0)) / 52)
    return rows


def markov(rng, inside, n):
    s = inside
    p11 = ((s[:-1] == 1) & (s[1:] == 1)).sum() / max(1, (s[:-1] == 1).sum())
    p01 = ((s[:-1] == 0) & (s[1:] == 1)).sum() / max(1, (s[:-1] == 0).sum())
    x = np.empty(n)
    x[0] = float(rng.random() < s.mean())
    u = rng.random(n)
    for k in range(1, n):
        x[k] = float(u[k] < (p11 if x[k - 1] == 1 else p01))
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p102_liquidez_fed_btc_resultado.json')
    guard(a.reserved, out)
    rows = build()
    per = ('2022-01-01', '2026-11-30') if a.reserved else ('2015-01-01', '2021-12-31')
    ks = [k for k in sorted(rows) if per[0] <= k <= per[1]]
    R = np.array([rows[k]['r'] for k in ks])
    T = np.array([rows[k]['t'] for k in ks])
    ins = np.array([float(rows[k]['s']) for k in ks])
    n = len(ks)
    st_, stp = strat(R, T, ins, COST), strat(R, T, ins, PESS)
    xs, xb = st_ - T, R - T
    d, dp = sh(xs) - sh(xb), sh(stp - T) - sh(xb)
    h = n // 2
    d1, d2 = sh(xs[:h]) - sh(xb[:h]), sh(xs[h:]) - sh(xb[h:])
    rng = np.random.default_rng(SEED)
    nb, stt = int(np.ceil(n / BLK)), np.arange(0, n - BLK + 1)
    bs = []
    for _ in range(BOOT):
        ix = np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]
        bs.append(sh(xs[ix]) - sh(xb[ix]))
    bs = np.sort(bs)
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    ex_in, ex_out = float(xb[ins == 1].mean()), float(xb[ins == 0].mean())
    rnd = [sh(strat(R, T, markov(rng, ins, n), COST) - T) for _ in range(NRAND)]
    p95 = float(np.percentile(rnd, 95))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    annf = lambda x: float(np.prod(1 + x) ** (52 / x.size) - 1)  # noqa: E731
    print(f'== P102 {tag}: {n} semanas ({ks[0]} -> {ks[-1]})  dentro {ins.mean():.0%}  '
          f'cambios {np.abs(np.diff(ins)).sum() / n * 52:.1f}/año')
    print(f'  Sharpe regla {sh(xs):.3f} vs BTC {sh(xb):.3f}  diferencia {d:+.3f}  CI95 [{ci[0]:+.3f}, {ci[1]:+.3f}]  '
          f'mitades {d1:+.3f} / {d2:+.3f}  pesimista {dp:+.3f}')
    print(f'  exceso medio semanal de BTC: dentro {ex_in:+.3%} vs fuera {ex_out:+.3%}')
    print(f'  azar (Markov): mediana {np.median(rnd):.3f}  p95 {p95:.3f}')
    print(f'  anual regla {annf(st_):+.1%} (caída máx {mdd(st_):+.1%}) | BTC {annf(R):+.1%} (caída máx {mdd(R):+.1%})')
    for y in sorted({k[:4] for k in ks}):
        m = np.array([k[:4] == y for k in ks])
        print(f'    {y}: dentro {ins[m].mean():.0%}  regla {np.prod(1 + st_[m]) - 1:+.0%}  BTC {np.prod(1 + R[m]) - 1:+.0%}')
    if a.reserved:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '6_azar_p95': sh(xs) > p95}
    else:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': d1 > 0 and d2 > 0,
                '4_pesimista>0': dp > 0, '5_dentro>fuera': ex_in > ex_out, '6_azar_p95': sh(xs) > p95}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P102 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(semanas=n, periodo=[ks[0], ks[-1]], dentro=float(ins.mean()), sharpe=[sh(xs), sh(xb)], dif_sharpe=d,
                   ci=list(ci), mitades=[d1, d2], pesimista=dp, exceso_dentro_fuera=[ex_in, ex_out], azar_p95=p95,
                   anual=[annf(st_), annf(R)], caida=[mdd(st_), mdd(R)], criterios={k: bool(v) for k, v in crit.items()},
                   PASA=ok, criterio='docs/p102_liquidez_fed_btc_criterio.md (accfe6e + enmienda 1 258edd4)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
