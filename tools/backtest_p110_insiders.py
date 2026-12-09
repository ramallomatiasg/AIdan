"""P110 — compras de insiders (Form 4) en el S&P 500 actual, corte transversal mensual.

Criterio declarado antes de medir: docs/p110_insiders_form4_criterio.md (1f32a64).
Read-only: sin MT5, no toca la DB. Datos: .cache_p110/ (purchases.csv de fetch_p110_parse_sec.py, px/ Yahoo mensual).

  python tools/backtest_p110_insiders.py              # señales abr-2006 -> dic-2015
  python tools/backtest_p110_insiders.py --reserved   # señales 2016 -> hasta donde hay datos, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

COST, BOOT, SEED, BLK, NSORT, MINA = 0.0010, 5000, 20261208, 6, 300, 3
C = os.path.join(ROOT, '.cache_p110')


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
    out = os.path.join(ROOT, 'docs', 'p110_insiders_resultado.json')
    guard(a.reserved, out)
    tks = json.load(open(os.path.join(C, 'sp500.json')))
    px = {}
    for t in tks:
        f = os.path.join(C, 'px', f'{t}.json')
        if os.path.exists(f):
            px[t] = json.load(open(f))
    P = pd.DataFrame(px).sort_index()
    R = P.shift(-1) / P - 1          # retorno del mes m: del primer precio de m al de m+1
    pur = pd.read_csv(os.path.join(C, 'purchases.csv'))
    for c in ('TRANS_DATE', 'FILING_DATE'):
        pur[c] = pd.to_datetime(pur[c], errors='coerce')
    pur = pur.dropna()
    pur = pur[pur['ISSUERTRADINGSYMBOL'].isin(px) & (pur['FILING_DATE'] >= pur['TRANS_DATE'])
              & (pur['TRANS_DATE'].dt.year >= 2005) & (pur['FILING_DATE'].dt.year <= 2026)]
    print(f'universo con precio {len(px)}/{len(tks)}; compras en esas acciones {len(pur)}')
    per = ('2016-01', '2026-02') if a.reserved else ('2006-04', '2015-12')
    months = [m for m in R.index if per[0] <= m <= per[1]]
    rng = np.random.default_rng(SEED)
    diff, ctrl, nA = [], [], []
    skipped = 0
    for m in months:
        end = pd.Timestamp(m + '-01') + pd.offsets.MonthEnd(0)       # fin del mes de señal
        w = pur[(pur['FILING_DATE'] <= end) & (pur['TRANS_DATE'] > end - pd.DateOffset(months=3))
                & (pur['TRANS_DATE'] <= end)]
        cnt = w.groupby('ISSUERTRADINGSYMBOL')['RPTOWNERCIK'].nunique()
        r = R.loc[m].dropna()
        A = [t for t in cnt[cnt >= 2].index if t in r.index]
        B = [t for t in r.index if t not in set(A)]
        if len(A) < MINA or len(B) < 20:
            skipped += 1
            continue
        d = r[A].mean() - r[B].mean() - COST
        sims = []
        for _ in range(NSORT):
            s = rng.choice(r.index.values, len(A), replace=False)
            rest = r.drop(s)
            sims.append(r[s].mean() - rest.mean())
        diff.append(d)
        ctrl.append(np.mean(sims))
        nA.append(len(A))
    diff, ctrl = np.array(diff), np.array(ctrl)
    n = len(diff)
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P110 {tag}: {n} meses válidos de {len(months)} (excluidos {skipped} con <{MINA} en A)')
    if n < 12:
        print('  >>> sin veredicto: pocos meses válidos')
        return
    h = n // 2
    ci = bootci(diff, rng)
    # control: bootstrap sobre meses del diferencial del azar (mismas cantidades) ⇒ media bajo H0
    null = np.array([ctrl[rng.integers(0, n, n)].mean() for _ in range(BOOT)]) - COST
    p = float((null >= diff.mean()).mean())
    p95 = float(np.quantile(null, .95))
    print(f'  diferencial neto {diff.mean():+.3%}/mes ({diff.mean()*12:+.1%}/año)  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades '
          f'{diff[:h].mean():+.3%} / {diff[h:].mean():+.3%}  positivos {(diff > 0).mean():.0%}')
    print(f'  control azar: media {null.mean():+.3%}  p95 {p95:+.3%}  p unilateral {p:.3f}   n medio grupo A {np.mean(nA):.1f}')
    if a.reserved:
        crit = {'1_media>0': diff.mean() > 0, '2_CI_inf>0': ci[0] > 0, '4_supera_p95_azar': diff.mean() > p95}
    else:
        crit = {'1_media>0': diff.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': diff[:h].mean() > 0 and diff[h:].mean() > 0,
                '4_supera_p95_azar': diff.mean() > p95, '5_n>=60': n >= 60}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P110 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=per, diferencial=float(diff.mean()), ci=list(ci),
                   mitades=[float(diff[:h].mean()), float(diff[h:].mean())], p_azar=p, p95=p95, n_medio_A=float(np.mean(nA)),
                   universo=len(px), criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p110_insiders_form4_criterio.md (1f32a64)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
