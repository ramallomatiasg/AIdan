"""P106 — momentum de factores (Ehsani & Linnainmaa 2022): estar en los factores de French con 12 meses > 0.

Criterio declarado antes de medir: docs/p106_momentum_factores_criterio.md (a2e9d11).
Read-only: sin MT5, no toca la DB. Datos: .cache_p106/ (biblioteca pública de Ken French, retornos mensuales en %).

  python tools/backtest_p106_momentum_factores.py              # 1964-07 -> 1993-12
  python tools/backtest_p106_momentum_factores.py --reserved   # 1994-01 -> último mes, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, '.cache_p106')
OUT = os.path.join(ROOT, 'docs', 'p106_momentum_factores_resultado.json')
COST, PESS, BLK, BOOT, NRAND, SEED = 0.0010, 0.0020, 6, 5000, 1000, 20261205
FACT = ['Mkt-RF', 'SMB', 'HML', 'RMW', 'CMA', 'Mom']


def read_monthly(path):
    """Primer bloque de filas YYYYMM del CSV de French (el mensual; después vienen los anuales)."""
    rows, hdr, started = {}, None, False
    for line in open(path, encoding='latin-1'):
        p = [x.strip() for x in line.strip().split(',')]
        if len(p) > 1 and p[0] == '' and hdr is None:
            hdr = p[1:]
            continue
        if hdr and len(p[0]) == 6 and p[0].isdigit():
            started = True
            rows[p[0][:4] + '-' + p[0][4:]] = dict(zip(hdr, (float(x) / 100 for x in p[1:])))
        elif started:
            break
    return rows


def sharpe(x):
    x = np.asarray(x)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(12)) if len(x) > 2 and x.std() > 0 else 0.0


def run(W, X):
    """W: pesos (n x 6) decididos al cierre del mes anterior; X: excesos del mes. Devuelve exceso bruto y turnover."""
    gross = (W * X).sum(1)
    turn = np.abs(np.diff(np.vstack([np.zeros(6), W]), axis=0)).sum(1)
    return gross, turn


def weights(inside):
    k = inside.sum(1, keepdims=True)
    return np.where(k > 0, inside / np.maximum(k, 1), 0.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    if a.reserved:
        if not os.path.exists(OUT) or not json.load(open(OUT)).get('PASA'):
            sys.exit('reserva bloqueada: el descubrimiento no pasó (o no se corrió)')
    f5 = read_monthly(os.path.join(C, 'F-F_Research_Data_5_Factors_2x3.csv'))
    mo = read_monthly(os.path.join(C, 'F-F_Momentum_Factor.csv'))
    ms = sorted(m for m in f5 if m in mo)
    X_all = np.array([[f5[m][f] if f != 'Mom' else mo[m]['Mom'] for f in FACT] for m in ms])
    print(f'datos: {len(ms)} meses {ms[0]} -> {ms[-1]}')
    # señal: suma de los 12 meses previos (m-12..m-1 respecto del mes que se opera)
    sig = np.full(X_all.shape, np.nan)
    for i in range(12, len(ms)):
        sig[i] = X_all[i - 12:i].sum(0)
    period = ('1994-01', ms[-1]) if a.reserved else ('1964-07', '1993-12')
    idx = [i for i, m in enumerate(ms) if period[0] <= m <= period[1] and i >= 12]
    M = [ms[i] for i in idx]
    X, S = X_all[idx], sig[idx]
    inside = (S > 0).astype(float)
    W = weights(inside)
    g, turn = run(W, X)
    st, stp = g - COST * turn, g - PESS * turn
    Wb = np.full_like(W, 1 / 6)
    gb, tb = run(Wb, X)
    bench = gb  # peso igual fijo: sin turnover salvo la entrada, se ignora
    n = len(M)
    d = sharpe(st) - sharpe(bench)
    dp = sharpe(stp) - sharpe(bench)
    h = n // 2
    d1 = sharpe(st[:h]) - sharpe(bench[:h])
    d2 = sharpe(st[h:]) - sharpe(bench[h:])
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLK))
    starts = np.arange(0, n - BLK + 1)
    bs = []
    for _ in range(BOOT):
        ix = np.concatenate([np.arange(s, s + BLK) for s in rng.choice(starts, nb)])[:n]
        bs.append(sharpe(st[ix]) - sharpe(bench[ix]))
    bs = np.sort(bs)
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    pos, neg = X[inside == 1], X[inside == 0]
    k = inside.sum(1).astype(int)
    rnd = []
    for _ in range(NRAND):
        R = np.zeros_like(inside)
        for i, kk in enumerate(k):
            if kk:
                R[i, rng.choice(6, kk, replace=False)] = 1
        gr, tr = run(weights(R), X)
        rnd.append(sharpe(gr - COST * tr))
    p95 = float(np.percentile(rnd, 95))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P106 {tag}: {n} meses ({M[0]} -> {M[-1]})  factores dentro (media) {k.mean():.2f}/6  '
          f'meses sin ninguno {int((k == 0).sum())}  turnover medio {turn.mean():.2f}/mes')
    print(f'  Sharpe regla {sharpe(st):.3f} vs 6 a peso igual {sharpe(bench):.3f}  diferencia {d:+.3f}  '
          f'CI95 [{ci[0]:+.3f}, {ci[1]:+.3f}]  mitades {d1:+.3f} / {d2:+.3f}  pesimista {dp:+.3f}')
    print(f'  retorno medio del mes siguiente: factor con 12m>0 {pos.mean():+.3%}  vs  12m<=0 {neg.mean():+.3%}')
    print(f'  exceso anual: regla {st.mean() * 12:+.2%} (vol {st.std(ddof=1) * np.sqrt(12):.1%})  |  peso igual '
          f'{bench.mean() * 12:+.2%} (vol {bench.std(ddof=1) * np.sqrt(12):.1%})')
    print(f'  azar (misma cantidad de factores): mediana {np.median(rnd):.3f}  p95 {p95:.3f}')
    for j, f in enumerate(FACT):
        xin, xout = X[inside[:, j] == 1, j], X[inside[:, j] == 0, j]
        print(f'    {f:7s} dentro {len(xin):3d} meses {xin.mean() if len(xin) else 0:+.3%}  |  '
              f'fuera {len(xout):3d} {xout.mean() if len(xout) else 0:+.3%}')
    if a.reserved:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '6_azar_p95': sharpe(st) > p95}
    else:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': d1 > 0 and d2 > 0,
                '4_pesimista>0': dp > 0, '5_pos>neg': pos.mean() > neg.mean(), '6_azar_p95': sharpe(st) > p95}
    for kk, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {kk}")
    ok = bool(all(crit.values()))
    print(f'  >>> P106 {tag}: {"PASA" if ok else "NO PASA"}')
    path = OUT.replace('.json', '_reserva.json') if a.reserved else OUT
    json.dump(dict(meses=n, periodo=[M[0], M[-1]], sharpe=[sharpe(st), sharpe(bench)], dif_sharpe=d, ci=list(ci),
                   mitades=[d1, d2], pesimista=dp, pos_neg=[float(pos.mean()), float(neg.mean())], azar_p95=p95,
                   criterios={kk: bool(v) for kk, v in crit.items()}, PASA=ok,
                   criterio='docs/p106_momentum_factores_criterio.md (a2e9d11)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
