"""P101 — presión de cobertura (COT comerciales / OI): largo 2 más cortos, corto 2 más largos, ETFs, mensual.

Criterio declarado antes de medir: docs/p101_presion_cobertura_criterio.md (2caaf68).
Read-only: sin MT5, no toca la DB. Datos: .cache_p101/cot_*.json (CFTC legacy futuros) y .cache_p101/<ETF>.json (Yahoo).

  python tools/backtest_p101_presion_cobertura.py              # oct-2011 -> dic-2018
  python tools/backtest_p101_presion_cobertura.py --reserved   # ene-2019 -> nov-2026, solo si pasó
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p89_sentimiento_michigan import sharpe, mdd, ann  # noqa: E402

PAIRS = [('gold', 'GLD'), ('silver', 'SLV'), ('crude', 'USO'), ('natgas', 'UNG'), ('corn', 'CORN'), ('wheat', 'WEAT'),
         ('soy', 'SOYB')]
COST, PESS, BOOT, NRAND, SEED, BLK = 0.0010, 0.0020, 5000, 1000, 20261203, 6


def load():
    c = os.path.join(ROOT, '.cache_p101')
    cot, px = {}, {}
    for k, e in PAIRS:
        d = {}
        for r in json.load(open(os.path.join(c, f'cot_{k}.json'))):
            oi = float(r['open_interest_all'])
            if oi > 0:
                d[r['report_date_as_yyyy_mm_dd'][:10]] = (float(r['comm_positions_long_all']) -
                                                         float(r['comm_positions_short_all'])) / oi
        cot[k] = sorted(d.items())
        px[e] = json.load(open(os.path.join(c, f'{e}.json')))
    cal = sorted(set.intersection(*[set(v) for v in px.values()]))
    ends = [cal[i] for i in range(len(cal) - 1) if cal[i][:7] != cal[i + 1][:7]]
    return cot, px, ends


def hp_at(series, day):
    lim = (dt.date.fromisoformat(day) - dt.timedelta(days=3)).isoformat()
    v = [x for d, x in series if d <= lim]
    return v[-1] if v else None


def build(cot, px, ends):
    """Devuelve meses, matriz de retornos (meses x 7) y HP (meses x 7) decidido al cierre del mes anterior."""
    ms, R, H = [], [], []
    for a, b in zip(ends[:-1], ends[1:]):
        h = [hp_at(cot[k], a) for k, _ in PAIRS]
        if any(x is None for x in h):
            continue
        ms.append(b[:7])
        R.append([px[e][b] / px[e][a] - 1 for _, e in PAIRS])
        H.append(h)
    return ms, np.array(R), np.array(H)


def run(R, W, cost):
    prev = np.zeros(R.shape[1])
    out = []
    for r, w in zip(R, W):
        out.append(float(w @ r) - cost * np.abs(w - prev).sum())
        prev = w
    return np.array(out)


def weights_rule(H):
    W = np.zeros(H.shape)
    for i, h in enumerate(H):
        o = np.argsort(h, kind='stable')
        W[i, o[:2]] = 0.5
        W[i, o[-2:]] = -0.5
    return W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p101_presion_cobertura_resultado.json')
    guard(a.reserved, out)
    ms, R, H = build(*load())
    period = ('2019-01', '2026-11') if a.reserved else ('2011-10', '2018-12')
    sel = np.array([period[0] <= m <= period[1] for m in ms])
    ms = [m for m, s in zip(ms, sel) if s]
    R, H = R[sel], H[sel]
    n = len(ms)
    W = weights_rule(H)
    x, xp = run(R, W, COST), run(R, W, PESS)
    rng = np.random.default_rng(SEED)
    nb, stt = int(np.ceil(n / BLK)), np.arange(0, n - BLK + 1)
    bs = np.sort([x[np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]].mean()
                  for _ in range(BOOT)])
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    h = n // 2
    rnd = []
    for _ in range(NRAND):
        Wr = np.zeros(H.shape)
        for i in range(n):
            p = rng.permutation(7)
            Wr[i, p[:2]], Wr[i, p[2:4]] = 0.5, -0.5
        rnd.append(sharpe(run(R, Wr, COST)))
    p95 = float(np.percentile(rnd, 95))
    lg = np.array([R[i][W[i] > 0].mean() for i in range(n)])
    sh = np.array([R[i][W[i] < 0].mean() for i in range(n)])
    ew = R.mean(axis=1)
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P101 presión de cobertura {tag}: {n} meses ({ms[0]} -> {ms[-1]})')
    print(f'  media mensual neta {x.mean():+.3%}  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {x[:h].mean():+.3%} / '
          f'{x[h:].mean():+.3%}  pesimista {xp.mean():+.3%}')
    print(f'  Sharpe {sharpe(x):.3f}  azar mediana {np.median(rnd):.3f} p95 {p95:.3f}  anual {ann(x):+.2%}  '
          f'caída máx {mdd(x):+.1%}')
    print(f'  patas: larga {lg.mean():+.3%}  peso igual {ew.mean():+.3%}  corta {sh.mean():+.3%}')
    cnt = {e: [int((W[:, j] > 0).sum()), int((W[:, j] < 0).sum())] for j, (_, e) in enumerate(PAIRS)}
    print('  meses largo/corto por ETF: ' + '  '.join(f'{e} {v[0]}/{v[1]}' for e, v in cnt.items()))
    if a.reserved:
        crit = {'1_media>0': x.mean() > 0, '2_CI_inf>0': ci[0] > 0, '5_azar_p95': sharpe(x) > p95}
    else:
        crit = {'1_media>0': x.mean() > 0, '2_CI_inf>0': ci[0] > 0,
                '3_dos_mitades>0': x[:h].mean() > 0 and x[h:].mean() > 0, '4_pesimista>0': xp.mean() > 0,
                '5_azar_p95': sharpe(x) > p95, '6_patas': lg.mean() > ew.mean() > sh.mean()}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P101 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=[ms[0], ms[-1]], media=float(x.mean()), ci=list(ci),
                   mitades=[float(x[:h].mean()), float(x[h:].mean())], pesimista=float(xp.mean()), sharpe=sharpe(x),
                   azar_p95=p95, patas=[float(lg.mean()), float(ew.mean()), float(sh.mean())], meses_por_etf=cnt,
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p101_presion_cobertura_criterio.md (2caaf68)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
