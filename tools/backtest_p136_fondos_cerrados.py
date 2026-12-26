"""P136 — fondos cerrados con descuento inusual contra el promedio de fondos (Pontiff 1995).

Criterio declarado antes de medir: docs/p136_fondos_cerrados_criterio.md (bea26e7).
Read-only: sin MT5, no toca la DB. Datos: .cache_p136/ (Yahoo, precio y valor de cartera), .cache_p134/ (SPY, IEF), .cache_p50/dtb3.json.

  python tools/backtest_p136_fondos_cerrados.py [--selftest | --reserved]
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p89_sentimiento_michigan import step  # noqa: E402
from backtest_p108_angeles_caidos import bootci  # noqa: E402
from backtest_p116_p118_premios_etf import mdd, ols, sh  # noqa: E402

COST, PESS, SEED, REPS, WIN, MINOBS, MINF = 0.0020, 0.0035, 20261225, 1000, 252, 200, 5
C = os.path.join(ROOT, '.cache_p136')


def load():
    """cal, raw, adj, nav (con hasta 7 días de arrastre), tipo por fondo, excluidos por splits."""
    j = lambda p: json.load(open(p))  # noqa: E731
    spy, ief = (j(os.path.join(ROOT, '.cache_p134', f'{t}.json')) for t in ('SPY', 'IEF'))
    cal = [d for d in sorted(set(spy) & set(ief)) if d >= '2003-01-01']
    days = [dt.date.fromisoformat(d) for d in cal]
    kinds, names, bad, cols = [], [], [], []
    for t, k in j(os.path.join(C, '_lista.json')).items():
        r = j(os.path.join(C, f'{t}.json'))
        if r.get('px_splits') != r.get('nav_splits'):
            bad.append(t)
            continue
        raw, adj, nav = (np.full(len(cal), np.nan) for _ in range(3))
        last, ld = np.nan, None
        for i, d in enumerate(cal):
            if d in r['px']:
                raw[i], adj[i] = r['px'][d]
            if d in r['nav']:
                last, ld = r['nav'][d][0], days[i]
            if ld and (days[i] - ld).days <= 7:
                nav[i] = last
        cols.append((raw, adj, nav))
        kinds.append(k)
        names.append(t)
    raw, adj, nav = (np.array([c[i] for c in cols]).T for i in range(3))
    f = lambda x: np.array([x[d] for d in cal])  # noqa: E731
    return cal, raw, adj, nav, np.array(kinds), names, bad, f(spy), f(ief)


def signal(disc, p):
    """Descuento en p menos su promedio de las WIN ruedas previas; nan si faltan datos."""
    if p < WIN:
        return np.full(disc.shape[1], np.nan)
    w = disc[p - WIN:p]
    n = (~np.isnan(w)).sum(0)
    return np.where(n >= MINOBS, disc[p] - np.nansum(w, 0) / np.maximum(n, 1), np.nan)


def run(cal, raw, adj, nav, kinds, lo, hi, rng):
    disc = raw / nav - 1
    disc[(disc < -.5) | (disc > 1)] = np.nan
    U = [i for i in range(len(cal) - 1) if cal[i][:7] != cal[i + 1][:7]]
    w0 = np.zeros(raw.shape[1])
    out = []
    for u, x in zip(U[:-1], U[1:]):
        if not lo <= cal[x][:7] <= hi:
            continue
        s = signal(disc, u - 1)
        ok = ~np.isnan(s) & ~np.isnan(adj[u]) & ~np.isnan(adj[x])
        r = np.where(ok, adj[x] / adj[u] - 1, 0)
        groups = [np.nonzero(ok & (kinds == k))[0] for k in sorted(set(kinds))]
        groups = [g for g in groups if len(g) >= MINF]
        q = [max(1, round(.2 * len(g))) for g in groups]
        tot = sum(q)
        w = np.zeros(len(s))
        bench, rnd, per = 0.0, np.zeros(REPS), {}
        for g, m in zip(groups, q):
            pick = g[np.argsort(s[g], kind='stable')[:m]]
            w[pick] = 1 / tot
            bench += r[g].mean() * m / tot
            rnd += r[g][np.argsort(rng.random((REPS, len(g))), 1)[:, :m]].sum(1) / tot
            per[kinds[g[0]]] = r[pick].mean() - r[g].mean()
        out.append(dict(m=cal[x][:7], u=u, x=x, port=float(w @ r), bench=bench, rnd=rnd - bench, per=per,
                        rot=float(np.abs(w - w0).sum()), n=sum(map(len, groups)), sel=tot))
        w0 = w * (1 + r) / (1 + w @ r)
    return out


def evaluate(D, lo, hi, reserved, tag, rf=None):
    cal, raw, adj, nav, kinds, spy, ief = D
    R = run(cal, raw, adj, nav, kinds, lo, hi, np.random.default_rng(SEED))
    v = lambda k: np.array([z[k] for z in R])  # noqa: E731
    port, gross, rot = v('port'), v('port') - v('bench'), v('rot')
    net, pes = gross - rot * COST, gross - rot * PESS
    n, h = len(net), len(net) // 2
    ci = bootci(net, np.random.default_rng(SEED))
    p95 = float(np.percentile(np.array([z['rnd'] for z in R]).mean(0), 95))
    f = np.array([rf(dt.date.fromisoformat(cal[z['u']])) / 12 if rf else 0 for z in R])
    e = lambda p: np.array([p[z['x']] / p[z['u']] - 1 for z in R]) - f  # noqa: E731
    pex = port - rot * COST - f
    bench_ex = v('bench') - f
    b = ols(pex, [e(spy), e(ief)])
    bb = ols(bench_ex, [e(spy), e(ief)])
    print(f'== P136 {tag}: {n} meses ({R[0]["m"]} -> {R[-1]["m"]}), fondos {v("n").min()}-{v("n").max()}, elegidos {v("sel").min()}-{v("sel").max()}')
    print(f'  elegidos - promedio: bruto {gross.mean():+.3%}  rotación {rot.mean():.2f} (costo {rot.mean() * COST:.3%})  neto {net.mean():+.3%}/mes '
          f'CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {net[:h].mean():+.3%} / {net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    print(f'  azar p95 {p95:+.3%} · alfa neto sobre SPY+IEF {b[0]:+.3%}/mes (betas {b[1]:+.2f}, {b[2]:+.2f}); el promedio de fondos {bb[0]:+.3%}')
    print(f'  descriptivo: exceso sobre la letra {pex.mean():+.3%}/mes (promedio {bench_ex.mean():+.3%}) · Sharpe {sh(pex):.2f} vs {sh(bench_ex):.2f} · '
          f'peor mes {pex.min():+.1%} · caída máx {mdd(pex):.1%} (promedio {mdd(bench_ex):.1%})')
    per = {k: float(np.mean([z['per'][k] for z in R if k in z['per']])) for k in sorted(set(kinds)) if any(k in z['per'] for z in R)}
    print('  bruto por tipo: ' + '  '.join(f'{k} {x:+.3%}' for k, x in per.items()))
    ys = sorted({z['m'][:4] for z in R})
    print('  neto por año: ' + '  '.join(f"{y} {net[[z['m'][:4] == y for z in R]].sum():+.1%}" for y in ys))
    crit = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0,
            '4_pesimista>0': pes.mean() > 0, '5_bruto>p95_azar': gross.mean() > p95, '6_alfa_pieza>0': b[0] > 0}
    if reserved:
        crit = {k: x for k, x in crit.items() if k[0] in '1256'}
    for k, x in crit.items():
        print(f"    [{'OK ' if x else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P136 {tag}: {"PASA" if ok else "NO PASA"}')
    return dict(meses=n, periodo=[R[0]['m'], R[-1]['m']], bruto=float(gross.mean()), rotacion=float(rot.mean()), neto=float(net.mean()),
                ci=list(ci), mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()), azar_p95=p95,
                alfa_pieza=float(b[0]), betas=[float(b[1]), float(b[2])], alfa_promedio_fondos=float(bb[0]), exceso_letra=float(pex.mean()),
                exceso_letra_promedio=float(bench_ex.mean()), peor_mes=float(pex.min()), caida_max=mdd(pex), por_tipo=per,
                mensual={z['m']: float(x + y) for z, x, y in zip(R, pex, f)}, criterios={k: bool(x) for k, x in crit.items()}, PASA=ok,
                criterio='docs/p136_fondos_cerrados_criterio.md (bea26e7)')


def selftest():
    rng = np.random.default_rng(3)
    cal, d = [], dt.date(2003, 1, 1)
    while len(cal) < 2600:
        if d.weekday() < 5:
            cal.append(d.isoformat())
        d += dt.timedelta(days=1)
    n, F = len(cal), 60
    kinds = np.array(['a', 'b', 'c'] * 20)
    m = np.exp(np.cumsum(rng.normal(.0002, .008, (n, 1)), 0))
    nav = m * np.exp(np.cumsum(rng.normal(0, .002, (n, F)), 0))
    eps = rng.normal(0, .006, (n, F))
    res = {}
    for name, phi in (('azar (descuento que no vuelve)', 1.0), ('con descuento que vuelve', .98)):
        x = np.zeros((n, F))
        for i in range(1, n):
            x[i] = phi * x[i - 1] + eps[i] * (.4 if phi == 1 else 1)
        px = nav * np.exp(x - .05)
        res[phi] = evaluate((cal, px, px, nav, kinds, m[:, 0], m[:, 0] ** .5), '2005-01', '2012-10', False, f'SELFTEST {name}')
    disc = px / nav - 1
    d2 = disc.copy()
    d2[1501:] = 9
    causal = np.array_equal(signal(disc, 1500), signal(d2, 1500))
    good = res[.98]['PASA'] and not res[1.0]['PASA'] and causal
    print('causal', causal, '· SELFTEST', 'OK' if good else 'FALLA')
    sys.exit(0 if good else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        selftest()
    out = os.path.join(ROOT, 'docs', 'p136_fondos_cerrados_resultado.json')
    guard(a.reserved, out)
    cal, raw, adj, nav, kinds, names, bad, spy, ief = load()
    print(f'fondos {len(names)}; excluidos por splits distintos: {" ".join(bad)}')
    lo, hi = ('2015-01', '2026-11') if a.reserved else ('2005-01', '2014-12')
    r = evaluate((cal, raw, adj, nav, kinds, spy, ief), lo, hi, a.reserved, 'RESERVA' if a.reserved else 'DESCUBRIMIENTO',
                 step(os.path.join(ROOT, '.cache_p50', 'dtb3.json'), .01))
    json.dump(r, open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
