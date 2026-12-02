"""P93 — EBP (Gilchrist-Zakrajsek, mes m-1) bajo su mediana de 10 años -> VFINX, si no letra; contra VFINX siempre.

Criterio declarado antes de medir: docs/p93_ebp_sp500_criterio.md (ea56b30).
Read-only: sin MT5, no toca la DB. Datos: .cache_p93/ebp.csv (Fed), .cache_p93/VFINX.json (Yahoo),
.cache_p50/dtb3.json (FRED DTB3). `evaluate` lo reusan P94 y P95.

  python tools/backtest_p93_ebp_sp500.py              # ene-1981 -> dic-2002
  python tools/backtest_p93_ebp_sp500.py --reserved   # ene-2003 -> oct-2026, solo si pasó
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p89_sentimiento_michigan import step, strat, sharpe, mdd, ann  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
DTB3 = os.path.join(ROOT, '.cache_p50', 'dtb3.json')
COST, PESS = 0.0005, 0.0010
BOOT, NRAND, SEED, BLK = 5000, 1000, 20261201, 6


def monthly(px_path, signal):
    """rows[mes] = retorno del activo y de la letra en el mes, con la señal decidida al cierre del mes anterior."""
    px = json.load(open(px_path))
    cal = sorted(px)
    tb = step(DTB3, 0.01)
    ends = [i for i in range(len(cal) - 1) if cal[i][:7] != cal[i + 1][:7]]
    rows = {}
    for a, b in zip(ends[:-1], ends[1:]):
        g = 1.0
        for i in range(a, b):
            g *= 1 + tb(dt.date.fromisoformat(cal[i + 1])) / 252
        sig = signal(cal[a][:7], cal[b][:7])
        if sig is None:
            continue
        rows[cal[b][:7]] = dict(s=sig, r=px[cal[b]] / px[cal[a]] - 1, t=g - 1)
    return rows


def evaluate(name, rows, period, reserved, out, criterio, rand_inside=None, bench='VFINX'):
    ms = [m for m in sorted(rows) if period[0] <= m <= period[1]]
    R = np.array([rows[m]['r'] for m in ms])
    T = np.array([rows[m]['t'] for m in ms])
    inside = np.array([float(rows[m]['s']) for m in ms])
    st_, stp = strat(R, T, inside, COST), strat(R, T, inside, PESS)
    xs, xb = st_ - T, R - T
    d = sharpe(xs) - sharpe(xb)
    dp = sharpe(stp - T) - sharpe(xb)
    n = len(ms)
    h = n // 2
    d1 = sharpe(xs[:h]) - sharpe(xb[:h])
    d2 = sharpe(xs[h:]) - sharpe(xb[h:])
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLK))
    stt = np.arange(0, n - BLK + 1)
    bs = []
    for _ in range(BOOT):
        ix = np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]
        bs.append(sharpe(xs[ix]) - sharpe(xb[ix]))
    bs = np.sort(bs)
    ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    ex_in, ex_out = float(xb[inside == 1].mean()), float(xb[inside == 0].mean())
    p = inside.mean()
    if rand_inside is None:
        rand_inside = lambda g: (g.random(n) < p).astype(float)  # noqa: E731
    rnd = [sharpe(strat(R, T, rand_inside(rng), COST) - T) for _ in range(NRAND)]
    p95 = float(np.percentile(rnd, 95))
    tag = 'RESERVA' if reserved else 'DESCUBRIMIENTO'
    print(f'== {name} {tag}: {n} meses ({ms[0]} -> {ms[-1]})  dentro {p:.0%}  '
          f'cambios {np.abs(np.diff(inside)).sum() / n * 12:.2f}/año')
    print(f'  Sharpe regla {sharpe(xs):.3f} vs {bench} {sharpe(xb):.3f}  diferencia {d:+.3f}  CI95 [{ci[0]:+.3f}, '
          f'{ci[1]:+.3f}]  mitades {d1:+.3f} / {d2:+.3f}  pesimista {dp:+.3f}')
    print(f'  exceso medio mensual de {bench}: dentro {ex_in:+.3%} vs fuera {ex_out:+.3%}')
    print(f'  azar: mediana {np.median(rnd):.3f}  p95 {p95:.3f}')
    print(f'  anual regla {ann(st_):+.2%} (vol {st_.std(ddof=1) * np.sqrt(12):.1%}, caída máx {mdd(st_):+.1%}) | {bench} '
          f'{ann(R):+.2%} (vol {R.std(ddof=1) * np.sqrt(12):.1%}, caída máx {mdd(R):+.1%}) | letra {ann(T):+.2%}')
    dec = {}
    for m, x1, x2 in zip(ms, xs, xb):
        dec.setdefault(m[:3] + '0s', [[], []])
        dec[m[:3] + '0s'][0].append(x1)
        dec[m[:3] + '0s'][1].append(x2)
    print('  diferencia de Sharpe por década: ' + '  '.join(
        f'{k} {sharpe(np.array(v[0])) - sharpe(np.array(v[1])):+.2f}' for k, v in sorted(dec.items())
        if len(v[0]) > 12))
    if reserved:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '6_azar_p95': sharpe(xs) > p95}
    else:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': d1 > 0 and d2 > 0,
                '4_pesimista>0': dp > 0, '5_dentro>fuera': ex_in > ex_out, '6_azar_p95': sharpe(xs) > p95}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> {name} {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if reserved else out
    json.dump(dict(meses=n, periodo=[ms[0], ms[-1]], dentro=float(p), sharpe=[sharpe(xs), sharpe(xb)], dif_sharpe=d,
                   ci=list(ci), mitades=[d1, d2], pesimista=dp, exceso_dentro_fuera=[ex_in, ex_out], azar_p95=p95,
                   anual=[ann(st_), ann(R), ann(T)], caida=[mdd(st_), mdd(R)],
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=criterio),
              open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')
    return ok


def guard(reserved, out):
    if reserved:
        prev = json.load(open(out)) if os.path.exists(out) else {}
        if not prev.get('PASA'):
            sys.exit('El descubrimiento no pasó (o no se corrió): la reserva no se mira.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p93_ebp_sp500_resultado.json')
    guard(a.reserved, out)
    ebp = {r['date'][:7]: float(r['ebp']) for r in csv.DictReader(open(os.path.join(ROOT, '.cache_p93', 'ebp.csv')))}
    em = sorted(ebp)

    def signal(dec_month, _ret_month):
        y, mo = int(dec_month[:4]), int(dec_month[5:7])
        prev = f'{y - (mo == 1)}-{12 if mo == 1 else mo - 1:02d}'
        if prev not in ebp:
            return None
        i = em.index(prev)
        hist = [ebp[x] for x in em[max(0, i - 120):i]]
        if len(hist) < 60:
            return None
        return 1 if ebp[prev] < float(np.median(hist)) else 0
    rows = monthly(os.path.join(ROOT, '.cache_p93', 'VFINX.json'), signal)
    evaluate('P93 EBP -> VFINX', rows, ('2003-01', '2026-10') if a.reserved else ('1981-01', '2002-12'),
             a.reserved, out, 'docs/p93_ebp_sp500_criterio.md (ea56b30)')


if __name__ == '__main__':
    main()
