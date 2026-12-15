"""P123 — premio del mes de anuncio de resultados (Frazzini & Lamont 2007).
Criterio: docs/p123_mes_de_resultados_criterio.md (0e80879). Leer contra eso.

Read-only, sin MT5, sin la DB de AIdan, sin red: solo lee .cache_p17/ (8-K 2.02 de EDGAR + Yahoo) con las funciones
de tools/backtest_p17_pead.py (universo principal de 400; los reservados 401-700 NO se tocan).
    python tools/backtest_p123_mes_resultados.py             # descubrimiento 2010-2017
    python tools/backtest_p123_mes_resultados.py --reserved  # 2018-01..2026-09: se niega si no paso
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p17_pead import CACHE, MAIN_N, to_et, universe  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
OUT = os.path.join(ROOT, 'docs', 'p123_mes_resultados_resultado.json')
C1, C2 = 0.0010, 0.0020
DESC = ('2010-01', '2017-12', '2014-01')
RES = ('2018-01', '2026-09', '2022-05')
N_CTRL, N_BOOT, BLOCK, SEED = 1000, 5000, 6, 20261214


def mi(ym):
    return int(ym[:4]) * 12 + int(ym[5:7]) - 1


def load():
    names = universe()[:MAIN_N]
    spy = json.load(open(os.path.join(CACHE, 'px', 'SPY.json')))
    ends = {}
    for d in sorted(spy):
        ends[mi(d[:7])] = d                       # último hábil de cada mes
    stocks = []
    for cik, sym, _ in names:
        pp = os.path.join(CACHE, 'px', f'{sym}.json')
        sp = os.path.join(CACHE, 'sec', f'{cik}.json')
        if not (os.path.exists(pp) and os.path.exists(sp)):
            continue
        px = json.load(open(pp))
        months = {mi(to_et(a).strftime('%Y-%m')) for a in json.load(open(sp))}
        if not px or not months:
            continue
        r = {}
        for m, d in ends.items():
            p0, p1 = px.get(ends.get(m - 1, '')), px.get(d)
            if p0 and p1 and p0[1] > 0:
                r[m] = p1[1] / p0[1] - 1
        stocks.append((sym, months, r))
    return stocks


def matrices(stocks, m0, m1):
    base = m0 - 16
    M = m1 - base + 1
    A = np.zeros((len(stocks), M), bool)
    R = np.full((len(stocks), M), np.nan)
    for k, (_, months, r) in enumerate(stocks):
        for x in months:
            if 0 <= x - base < M:
                A[k, x - base] = True
        for m, v in r.items():
            if 0 <= m - base < M:
                R[k, m - base] = v
    return A, R, base


def portfolio(mats, m0, m1, shifts=None):
    """Devuelve por mes: (L, S, rotación L, rotación S, nL, nS, todos) o None."""
    A, R, base = mats
    if shifts is not None:
        A = np.stack([np.roll(A[k], s) for k, s in enumerate(shifts)])
    cs = np.concatenate([np.zeros((A.shape[0], 1), int), np.cumsum(A, 1)], 1)
    out, wl_prev, ws_prev = [], None, None
    for m in range(m0, m1 + 1):
        c = m - base
        has = ~np.isnan(R[:, c])
        elig = has & ((cs[:, c] - cs[:, c - 12]) > 0)
        lm, sm = elig & A[:, c - 3], elig & ~A[:, c - 3]
        nl, ns = lm.sum(), sm.sum()
        if not nl or not ns:
            out.append(None)
            wl_prev = ws_prev = None
            continue
        wl, ws = lm / nl, sm / ns
        tl = np.abs(wl - wl_prev).sum() if wl_prev is not None else 2.0
        ts = np.abs(ws - ws_prev).sum() if ws_prev is not None else 2.0
        out.append((R[lm, c].mean(), R[sm, c].mean(), tl, ts, int(nl), int(ns), R[elig, c].mean()))
        wl_prev, ws_prev = wl, ws
    return out


def boot_block(v, seed=1):
    r = np.random.default_rng(seed)
    v = np.asarray(v)
    nb = int(np.ceil(len(v) / BLOCK))
    ms = []
    for _ in range(N_BOOT):
        st = r.integers(0, len(v) - BLOCK + 1, nb)
        ms.append(np.concatenate([v[s:s + BLOCK] for s in st])[:len(v)].mean())
    return float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))


def run(stocks, per, label):
    a, b, mid = per
    m0, m1, mm = mi(a), mi(b), mi(mid)
    mats = matrices(stocks, m0, m1)
    rows = portfolio(mats, m0, m1)
    ok = [(m0 + i, x) for i, x in enumerate(rows) if x]
    g = np.array([x[0] - x[1] for _, x in ok])
    rot = np.array([x[2] + x[3] for _, x in ok])
    net, pes = g - C1 * rot, g - C2 * rot
    ci = boot_block(net)
    first = np.array([m < mm for m, _ in ok])
    h1, h2 = net[first].mean(), net[~first].mean()
    rng = np.random.default_rng(SEED)
    ctrl = []
    for _ in range(N_CTRL):
        sh = rng.integers(1, 3, len(stocks))
        cr = [x for x in portfolio(mats, m0, m1, sh) if x]
        ctrl.append(np.mean([x[0] - x[1] for x in cr]))
    c95 = float(np.percentile(ctrl, 95))
    lo = np.array([x[0] - x[6] for _, x in ok])
    print(f'P123 mes de resultados — {label}: {len(ok)} meses, {len(stocks)} acciones con datos')
    print(f'  por pata: larga {np.mean([x[4] for _, x in ok]):.0f}  corta {np.mean([x[5] for _, x in ok]):.0f} acciones;'
          f' rotación media {rot.mean():.2f} (suma de las dos patas)')
    print(f'  spread bruto {g.mean()*100:+.3f}%/mes · neto {net.mean()*100:+.3f}%  CI95 [{ci[0]*100:+.3f}, {ci[1]*100:+.3f}]'
          f'  mitades {h1*100:+.3f} / {h2*100:+.3f}  pesimista {pes.mean()*100:+.3f}%')
    print(f'  control (ciclo corrido 1-2 meses): media {np.mean(ctrl)*100:+.3f}%  p95 {c95*100:+.3f}%')
    print(f'  descriptivo: solo-largo contra el universo elegible {lo.mean()*100:+.3f}%/mes bruto '
          f'(rotación de la pata larga {np.mean([x[2] for _, x in ok]):.2f})')
    yr = {}
    for (m, _), v in zip(ok, net):
        yr.setdefault(m // 12, []).append(v)
    print('  por año (neto):', ' · '.join(f'{y} {np.mean(v)*100:+.2f}' for y, v in sorted(yr.items())))
    checks = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_mitades>0': h1 > 0 and h2 > 0,
              '4_pesimista>0': pes.mean() > 0, '5_bruto>p95_control': g.mean() > c95}
    if label == 'reserva':
        checks = {k: v for k, v in checks.items() if k[0] in '125'}
    for k, v in checks.items():
        print(f'   [{"OK " if v else "NO "}] {k}')
    pasa = all(checks.values())
    print('  =>', 'PASA' if pasa else 'NO PASA')
    return {'pasa': bool(pasa), 'checks': {k: bool(v) for k, v in checks.items()}, 'gross': float(g.mean()),
            'net': float(net.mean()), 'ci': ci, 'halves': [float(h1), float(h2)], 'pes': float(pes.mean()),
            'ctrl_mean': float(np.mean(ctrl)), 'ctrl_p95': c95, 'long_only': float(lo.mean()), 'turnover': float(rot.mean())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    stocks = load()
    if a.reserved:
        if not os.path.exists(OUT) or not json.load(open(OUT)).get('desc', {}).get('pasa'):
            sys.exit('El descubrimiento no PASÓ: la reserva no se mira (criterio).')
        res = json.load(open(OUT))
        res['res'] = run(stocks, RES, 'reserva')
    else:
        res = {'desc': run(stocks, DESC, 'descubrimiento')}
    json.dump(res, open(OUT, 'w'), indent=1)


if __name__ == '__main__':
    main()
