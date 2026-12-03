"""P97 — reconstitución del Russell: largo IWM / corto SPY del último día hábil de abril al último viernes de junio.

Criterio declarado antes de medir: docs/p97_russell_reconstitucion_criterio.md (f45bc3e).
Read-only: sin MT5, no toca la DB. Datos: .cache_p97/IWM.json y .cache_p97/SPY.json (Yahoo ajustado).

  python tools/backtest_p97_russell.py              # 2001 -> 2013
  python tools/backtest_p97_russell.py --reserved   # 2014 -> 2026, solo si pasó
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
COST, PESS = 0.0020, 0.0040
BOOT, NRAND, SEED = 5000, 1000, 20261202


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p97_russell_resultado.json')
    if a.reserved:
        prev = json.load(open(out)) if os.path.exists(out) else {}
        if not prev.get('PASA'):
            sys.exit('El descubrimiento no pasó (o no se corrió): la reserva no se mira.')
    iwm = json.load(open(os.path.join(ROOT, '.cache_p97', 'IWM.json')))
    spy = json.load(open(os.path.join(ROOT, '.cache_p97', 'SPY.json')))
    cal = sorted(set(iwm) & set(spy))
    years = range(2014, 2027) if a.reserved else range(2001, 2014)

    def spread(i, j, cost):
        return (iwm[cal[j]] / iwm[cal[i]] - 1) - (spy[cal[j]] / spy[cal[i]] - 1) - cost

    res, resp, rev, wins = [], [], [], []
    for y in years:
        i = max(k for k, d in enumerate(cal) if d <= f'{y}-04-30')
        june = [d for d in cal if d.startswith(f'{y}-06')]
        fri = [d for d in june if dt.date.fromisoformat(d).weekday() == 4]
        lastfri = (dt.date(y, 6, 30) - dt.timedelta(days=(dt.date(y, 6, 30).weekday() - 4) % 7)).isoformat()
        j = max(k for k, d in enumerate(cal) if d <= lastfri)
        assert fri, y
        res.append(spread(i, j, COST))
        resp.append(spread(i, j, PESS))
        rev.append(-spread(j, j + 10, 0) - COST)
        wins.append((y, i, j))
        print(f'  {y}: {cal[i]} -> {cal[j]} ({j - i} ruedas)  neto {res[-1]:+.2%}  inversa 10r {rev[-1]:+.2%}')
    res, resp = np.array(res), np.array(resp)
    n = len(res)
    m = res.mean()
    rng = np.random.default_rng(SEED)
    bs = np.sort([res[rng.integers(0, n, n)].mean() for _ in range(BOOT)])
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    h = n // 2 + 1 if not a.reserved else n // 2  # 2001-2007 / 2008-2013
    m1, m2 = res[:h].mean(), res[h:].mean()
    # control: misma cantidad de ruedas, arranque al azar fuera del 15-abr -> 31-jul, terminando dentro del año
    pools = []
    for y, i, j in wins:
        L = j - i
        idx = [k for k, d in enumerate(cal) if d[:4] == str(y) and not (f'{y}-04-15' <= d <= f'{y}-07-31')
               and k + L < len(cal) and cal[k + L][:4] == str(y)]
        pools.append((idx, L))
    rnd = []
    for _ in range(NRAND):
        rnd.append(np.mean([spread(k, k + L, COST) for k, L in
                            ((int(rng.choice(idx)), L) for idx, L in pools)]))
    p95 = float(np.percentile(rnd, 95))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P97 Russell {tag}: {n} años  media neta {m:+.2%}  CI95 [{ci[0]:+.2%}, {ci[1]:+.2%}]  mitades '
          f'{m1:+.2%} / {m2:+.2%}  pesimista {resp.mean():+.2%}  mediana {np.median(res):+.2%}  '
          f'positivos {int((res > 0).sum())}/{n}')
    print(f'  azar: mediana {np.median(rnd):+.2%}  p95 {p95:+.2%}   (descriptivo) inversa 10 ruedas media '
          f'{np.mean(rev):+.2%}')
    if a.reserved:
        crit = {'1_media>0': m > 0, '2_CI_inf>0': ci[0] > 0, '6_azar_p95': m > p95}
    else:
        crit = {'1_media>0': m > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': m1 > 0 and m2 > 0,
                '4_pesimista>0': resp.mean() > 0, '5_mediana>0': np.median(res) > 0, '6_azar_p95': m > p95}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P97 Russell {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(anios=n, media=float(m), ci=list(ci), mitades=[float(m1), float(m2)], pesimista=float(resp.mean()),
                   mediana=float(np.median(res)), azar_p95=p95, inversa=float(np.mean(rev)),
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p97_russell_reconstitucion_criterio.md (f45bc3e)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
