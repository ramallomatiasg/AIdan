"""P91 — Prima de varianza (VIX^2/12 - varianza realizada 21 dias de SPY) sobre la mediana del descubrimiento -> SPY,
si no letra; contra SPY siempre (Bollerslev, Tauchen & Zhou 2009).

Criterio declarado antes de medir: docs/p91_prima_varianza_criterio.md (b4c2b61).
Read-only: sin MT5, no toca la DB. Datos: .cache_p91/^VIX.json y SPY.json (Yahoo), .cache_p50/dtb3.json (FRED DTB3).

  python tools/backtest_p91_prima_varianza.py              # ene-1994 -> dic-2009
  python tools/backtest_p91_prima_varianza.py --reserved   # ene-2010 -> oct-2026, solo si pasó
"""
import argparse, bisect, datetime as dt, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p89_sentimiento_michigan import strat, sharpe, mdd, ann, step  # mismas funciones, sin tocar

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
SPY = os.path.join(ROOT, '.cache_p91', 'SPY.json')
VIX = os.path.join(ROOT, '.cache_p91', '^VIX.json')
DTB3 = os.path.join(ROOT, '.cache_p50', 'dtb3.json')
OUT = os.path.join(ROOT, 'docs', 'p91_prima_varianza_resultado.json')
COST, PESS = 0.0005, 0.0010
BOOT, NRAND, SEED, BLK = 5000, 1000, 20261130, 6
DISC = ('1994-01', '2009-12')
RES = ('2010-01', '2026-10')


def build():
    px = json.load(open(SPY)); cal = sorted(px)
    vix = step(VIX); tb = step(DTB3, 0.01)
    lp = np.log(np.array([px[d] for d in cal]))
    ends = [i for i in range(len(cal) - 1) if cal[i][:7] != cal[i + 1][:7]]
    rows = {}
    for a, b in zip(ends[:-1], ends[1:]):
        if a < 21:
            continue
        rv = float(np.sum(np.diff(lp[a - 21:a + 1]) ** 2))
        vrp = (vix(dt.date.fromisoformat(cal[a])) / 100) ** 2 / 12 - rv
        g = 1.0
        for i in range(a, b):
            g *= 1 + tb(dt.date.fromisoformat(cal[i + 1])) / 252
        rows[cal[b][:7]] = dict(vrp=vrp, r=px[cal[b]] / px[cal[a]] - 1, t=g - 1)
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--reserved', action='store_true'); a = ap.parse_args()
    if a.reserved:
        prev = json.load(open(OUT)) if os.path.exists(OUT) else {}
        if not prev.get('PASA'):
            sys.exit('El descubrimiento no pasó (o no se corrió): la reserva no se mira.')
    rows = build()
    dm = [m for m in sorted(rows) if DISC[0] <= m <= DISC[1]]
    thr = float(np.median([rows[m]['vrp'] for m in dm]))   # fija, del descubrimiento
    lo, hi = RES if a.reserved else DISC
    ms = [m for m in sorted(rows) if lo <= m <= hi]
    R = np.array([rows[m]['r'] for m in ms]); T = np.array([rows[m]['t'] for m in ms])
    V = np.array([rows[m]['vrp'] for m in ms])
    inside = (V > thr).astype(float)
    st_ = strat(R, T, inside, COST); stp = strat(R, T, inside, PESS)
    xs, xb = st_ - T, R - T
    d = sharpe(xs) - sharpe(xb); dp = sharpe(stp - T) - sharpe(xb)
    n = len(ms); h = n // 2
    d1 = sharpe(xs[:h]) - sharpe(xb[:h]); d2 = sharpe(xs[h:]) - sharpe(xb[h:])
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLK)); stt = np.arange(0, n - BLK + 1); bs = []
    for _ in range(BOOT):
        ix = np.concatenate([np.arange(s, s + BLK) for s in rng.choice(stt, nb)])[:n]
        bs.append(sharpe(xs[ix]) - sharpe(xb[ix]))
    bs = np.sort(bs); ci = (float(bs[int(.025 * BOOT)]), float(bs[int(.975 * BOOT)]))
    ex_in = float(xb[inside == 1].mean()); ex_out = float(xb[inside == 0].mean())
    p = inside.mean()
    rnd = [sharpe(strat(R, T, (rng.random(n) < p).astype(float), COST) - T) for _ in range(NRAND)]
    p95 = float(np.percentile(rnd, 95))
    corr = float(np.corrcoef(V, xb)[0, 1])
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P91 prima de varianza -> SPY {tag}: {n} meses ({ms[0]} -> {ms[-1]})  umbral {thr:.5f}  dentro {p:.0%}  '
          f'cambios {np.abs(np.diff(inside)).sum() / n * 12:.2f}/año')
    print(f'  Sharpe regla {sharpe(xs):.3f} vs SPY {sharpe(xb):.3f}  diferencia {d:+.3f}  CI95 [{ci[0]:+.3f}, '
          f'{ci[1]:+.3f}]  mitades {d1:+.3f} / {d2:+.3f}  pesimista {dp:+.3f}')
    print(f'  exceso medio mensual de SPY: dentro {ex_in:+.3%} vs fuera {ex_out:+.3%}  | corr(VRP, exceso mes sig.) {corr:+.3f}')
    print(f'  azar: mediana {np.median(rnd):.3f}  p95 {p95:.3f}')
    print(f'  anual regla {ann(st_):+.2%} (vol {st_.std(ddof=1) * np.sqrt(12):.1%}, caída máx {mdd(st_):+.1%}) | SPY '
          f'{ann(R):+.2%} (vol {R.std(ddof=1) * np.sqrt(12):.1%}, caída máx {mdd(R):+.1%}) | letra {ann(T):+.2%}')
    dec = {}
    for m, x1, x2 in zip(ms, xs, xb):
        dec.setdefault(m[:3] + '0s', [[], []]); dec[m[:3] + '0s'][0].append(x1); dec[m[:3] + '0s'][1].append(x2)
    print('  diferencia de Sharpe por década: ' + '  '.join(
        f'{k} {sharpe(np.array(v[0])) - sharpe(np.array(v[1])):+.2f}' for k, v in sorted(dec.items())))
    if a.reserved:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '6_azar_p95': sharpe(xs) > p95}
    else:
        crit = {'1_dif_sharpe>0': d > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': d1 > 0 and d2 > 0,
                '4_pesimista>0': dp > 0, '5_dentro>fuera': ex_in > ex_out, '6_azar_p95': sharpe(xs) > p95}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P91 {tag}: {"PASA" if ok else "NO PASA"}')
    path = OUT.replace('.json', '_reserva.json') if a.reserved else OUT
    json.dump(dict(meses=n, umbral=thr, sharpe=[sharpe(xs), sharpe(xb)], dif_sharpe=d, ci=list(ci), mitades=[d1, d2],
                   pesimista=dp, exceso_dentro_fuera=[ex_in, ex_out], corr=corr, azar_p95=p95,
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p91_prima_varianza_criterio.md (b4c2b61)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
