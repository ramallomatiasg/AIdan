"""P109 — SRRIX (bonos catastróficos) exceso sobre la letra, mensual.

Criterio declarado antes de medir: docs/p109_bonos_catastroficos_criterio.md (ffea9da).
Read-only: sin MT5, no toca la DB. Datos: .cache_p109/ (Yahoo adjclose) y .cache_p108/DTB3.json.
Nota de datos: Yahoo entrega SRRIX con 1 precio por mes (fechado el día 1) ⇒ para TODOS los activos se usa el primer
precio de cada mes (retorno de inicio de mes a inicio del siguiente); el retorno de "ene-2014" es el de ene→feb.

  python tools/backtest_p109_bonos_catastroficos.py              # 2014 -> 2019
  python tools/backtest_p109_bonos_catastroficos.py --reserved   # 2020 -> nov-2026, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

PESS, BOOT, SEED, BLK = 0.0005, 5000, 20261208, 12


def first_of_month(path):
    px = json.load(open(path))
    me = {}
    for k in sorted(px):
        me.setdefault(k[:7], px[k])
    return me


def bootci(x, rng):
    n = len(x)
    nb, stt = int(np.ceil(n / BLK)), np.arange(0, n - BLK + 1)
    bs = np.sort([x[np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]].mean()
                  for _ in range(BOOT)])
    return float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p109_bonos_catastroficos_resultado.json')
    guard(a.reserved, out)
    d = {t: first_of_month(os.path.join(ROOT, '.cache_p109', f'{t}.json')) for t in ('SRRIX', 'SPY', 'IEF')}
    tb = first_of_month(os.path.join(ROOT, '.cache_p108', 'DTB3.json'))
    ms = sorted(set(d['SRRIX']) & set(d['SPY']) & set(d['IEF']) & set(tb))
    ret = {t: {ms[i]: d[t][ms[i + 1]] / d[t][ms[i]] - 1 for i in range(len(ms) - 1)} for t in d}
    per = ('2020-01', '2026-11') if a.reserved else ('2014-01', '2019-12')
    used = [m for m in ms[:-1] if per[0] <= m <= per[1]]
    rf = np.array([tb[m] / 100 / 12 for m in used])
    r = np.array([ret['SRRIX'][m] for m in used])
    g = r - rf
    n = len(g)
    pes = g - PESS
    h = n // 2
    rng = np.random.default_rng(SEED)
    ci = bootci(g, rng)
    X = np.column_stack([np.ones(n), [ret['SPY'][m] for m in used], [ret['IEF'][m] for m in used]])
    beta = np.linalg.lstsq(X, g, rcond=None)[0]
    resid = g - X @ beta
    ci_a = bootci(resid + beta[0], rng)
    sh = float(g.mean() / g.std(ddof=1) * np.sqrt(12))
    eq = np.cumprod(1 + r)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    ac = float(np.corrcoef(r[:-1], r[1:])[0, 1])
    cs = float(np.corrcoef(r, X[:, 1])[0, 1])
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P109 {tag}: {n} meses ({used[0]} -> {used[-1]})')
    print(f'  exceso {g.mean():+.3%}/mes ({g.mean()*12:+.1%}/año)  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades '
          f'{g[:h].mean():+.3%} / {g[h:].mean():+.3%}  pesimista {pes.mean():+.3%}  positivos {(g > 0).mean():.0%}')
    print(f'  alfa (SPY, IEF) {beta[0]:+.3%}/mes  CI95 [{ci_a[0]:+.3%}, {ci_a[1]:+.3%}]  betas SPY {beta[1]:+.3f} IEF {beta[2]:+.3f}')
    print(f'  Sharpe {sh:.2f}  peor mes {r.min():+.2%}  caída máx {mdd:+.1%}  autocorr lag1 {ac:+.2f}  corr SPY {cs:+.2f}')
    if a.reserved:
        crit = {'1_media>0': g.mean() > 0, '2_CI_inf>0': ci[0] > 0, '5_alfa>0_CI>0': beta[0] > 0 and ci_a[0] > 0}
    else:
        crit = {'1_media>0': g.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': g[:h].mean() > 0 and g[h:].mean() > 0,
                '4_pesimista>0': pes.mean() > 0, '5_alfa>0_CI>0': beta[0] > 0 and ci_a[0] > 0}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P109 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=[used[0], used[-1]], exceso=float(g.mean()), ci=list(ci),
                   mitades=[float(g[:h].mean()), float(g[h:].mean())], pesimista=float(pes.mean()),
                   alfa=float(beta[0]), ci_alfa=list(ci_a), sharpe=sh, peor_mes=float(r.min()), caida_max=mdd,
                   autocorr=ac, corr_spy=cs, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p109_bonos_catastroficos_criterio.md (ffea9da)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
