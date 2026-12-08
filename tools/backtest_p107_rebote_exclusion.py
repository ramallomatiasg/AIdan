"""P107 — rebote de las acciones excluidas del S&P 500 por tamaño (20 ruedas desde la fecha efectiva, contra SPY).

Criterio declarado antes de medir: docs/p107_rebote_exclusion_sp500_criterio.md (5d079fb).
Read-only: sin MT5, no toca la DB. Datos: .cache_p107/ (changes.csv de Wikipedia + adjclose Yahoo).

  python tools/backtest_p107_rebote_exclusion.py              # eventos 2000-2012
  python tools/backtest_p107_rebote_exclusion.py --reserved   # 2013 -> 2026-10, solo si pasó
"""
import argparse
import bisect
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

COST, PESS, H, BOOT, NRAND, SEED = 0.0010, 0.0030, 20, 5000, 1000, 20261207
C = os.path.join(ROOT, '.cache_p107')


def load(t):
    p = os.path.join(C, f'{t}.json')
    if not os.path.exists(p):
        return None
    px = json.load(open(p))
    ks = sorted(px)
    return ks, np.array([px[k] for k in ks])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p107_rebote_exclusion_resultado.json')
    guard(a.reserved, out)
    x = pd.read_csv(os.path.join(C, 'changes.csv'))
    x = x[x.reason.fillna('').str.lower().str.contains('market capitalization')].copy()
    x['date'] = pd.to_datetime(x['date'])
    lo, hi = ('2013-01-01', '2026-10-31') if a.reserved else ('2000-01-01', '2012-12-31')
    x = x[(x.date >= lo) & (x.date <= hi)]
    spk, spv = load('SPY')
    rng = np.random.default_rng(SEED)
    ev, falt, reus = [], [], []
    for _, r in x.iterrows():
        t = str(r.remt).replace('.', '-')
        d = load(t)
        if d is None:
            falt.append(t)
            continue
        ks, v = d
        ds = r.date.strftime('%Y-%m-%d')
        i = bisect.bisect_left(ks, ds)  # primera rueda >= fecha efectiva
        if i < 260 or i + H >= len(ks):
            reus.append(t)
            continue
        j = bisect.bisect_left(spk, ks[i])
        if j >= len(spk) or spk[j] != ks[i] or j + H >= len(spk) or spk[j + H] != ks[i + H]:
            reus.append(t)
            continue
        rs = v[i + H] / v[i] - 1
        rm = spv[j + H] / spv[j] - 1
        # control: ventanas al azar 260..20 ruedas antes
        ctrl = []
        for _ in range(NRAND):
            k = i - int(rng.integers(H, 261))
            jk = bisect.bisect_left(spk, ks[k])
            if jk >= len(spk) or spk[jk] != ks[k] or jk + H >= len(spk) or spk[jk + H] != ks[k + H]:
                ctrl.append(np.nan)
                continue
            ctrl.append((v[k + H] / v[k] - 1) - (spv[jk + H] / spv[jk] - 1))
        ev.append((ds, t, rs - rm, np.array(ctrl)))
    n = len(ev)
    print(f'eventos "market cap" en el período: {len(x)}  sin precio en Yahoo: {len(falt)}  serie insuficiente/ticker '
          f'reusado: {len(reus)}  usables: {n}')
    if falt:
        print('  faltan:', ' '.join(falt))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    if n < 25:
        print(f'  >>> P107 {tag}: SIN VEREDICTO (n={n} < 25)')
        json.dump(dict(n=n, PASA=False, sin_veredicto=True), open(out, 'w'))
        return
    ev.sort()
    g = np.array([e[2] for e in ev])
    net, pes = g - 2 * COST, g - 2 * PESS
    h = n // 2
    bs = np.sort([net[rng.integers(0, n, n)].mean() for _ in range(BOOT)])
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    cm = np.nanmean(np.vstack([e[3] for e in ev]), axis=0)  # media por corrida de control
    p95 = float(np.nanpercentile(cm, 95))
    print(f'== P107 {tag}: {n} eventos ({ev[0][0]} -> {ev[-1][0]})')
    print(f'  media bruta {g.mean():+.2%}  neta {net.mean():+.2%}  CI95 [{ci[0]:+.2%}, {ci[1]:+.2%}]  mediana {np.median(net):+.2%}'
          f'  mitades {net[:h].mean():+.2%} / {net[h:].mean():+.2%}  pesimista {pes.mean():+.2%}  positivos {(net > 0).mean():.0%}')
    print(f'  control (ventanas previas al azar): mediana {np.nanmedian(cm):+.2%}  p95 {p95:+.2%}')
    if a.reserved:
        crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '5_azar_p95': g.mean() > p95}
    else:
        crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
                '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0,
                '5_azar_p95': g.mean() > p95}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P107 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(n=n, faltan=len(falt), periodo=[ev[0][0], ev[-1][0]], bruta=float(g.mean()), neta=float(net.mean()),
                   ci=list(ci), mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()),
                   azar_p95=p95, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p107_rebote_exclusion_sp500_criterio.md (5d079fb)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
