"""P150 (hipotecas apalancadas REM), P151 (fondos municipales a fin de año) y P152 (carry de funding en oro PAXG).

Criterios declarados antes de medir: docs/p150_hipotecas_apalancadas_criterio.md (a304d5e), docs/p151_municipales_enero_criterio.md (e5b7858),
docs/p152_carry_oro_criterio.md (54e6327).
Read-only: sin MT5, sin claves, no toca la DB. Datos: tools/fetch_p150_p152_cache.py y .cache_p136/.

  python tools/backtest_p150_p152.py p150|p151|p152 [--reserved]
  python tools/backtest_p150_p152.py selftest
"""
import argparse
import bisect
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import backtest_p15_funding as p15  # noqa: E402
from backtest_p89_sentimiento_michigan import step  # noqa: E402
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p116_p118_premios_etf import ols  # noqa: E402
from backtest_p147_p149 import accrue, basic, ci, dd, group, load  # noqa: E402

SEED = 20270101
CFG = {'p150': dict(disc=('2007-06', '2015-12'), res=('2016-01', '2026-12'), doc='docs/p150_hipotecas_apalancadas_criterio.md (a304d5e)',
                    out='p150_hipotecas_apalancadas_resultado.json', keep='1256'),
       'p151': dict(disc=(2003, 2014), res=(2015, 2025), doc='docs/p151_municipales_enero_criterio.md (e5b7858)',
                    out='p151_municipales_enero_resultado.json', keep='12567'),
       'p152': dict(disc=('2025-04-03', '2026-04-01'), res=('2026-04-01', '2027-01-01'), doc='docs/p152_carry_oro_criterio.md (54e6327)',
                    out='p152_carry_oro_resultado.json', keep='12457')}
D = dt.date.fromisoformat


def bill():
    d = step(os.path.join(ROOT, '.cache_p150', 'DTB3.json'), .01)
    return lambda x: 365 * d(x) / (360 - 91 * d(x))


# ---------- P150
def p150(per, disc, px=None, rf=None):
    tk = ('REM', 'SPY', 'IEF', 'HYG')
    px, rf = px or {t: load('p150', t) for t in tk}, rf or bill()
    me = {}
    for k in sorted(set.intersection(*(set(v) for v in px.values()))):
        me[k[:7]] = k
    ms, ex = sorted(me), {}
    for a, b in zip(ms[:-1], ms[1:]):
        f = accrue(rf, D(me[a]), D(me[b]))
        ex[b] = [px[t][me[b]] / px[t][me[a]] - 1 - f for t in tk]
    arr = lambda p: np.array([ex[m] for m in ms[1:] if p[0] <= m <= p[1]])  # noqa: E731
    A, X = arr(disc), arr(per)
    b = ols(A[:, 0], [A[:, 1], A[:, 2], A[:, 3]])[1:]
    hed = X[:, 0] - X[:, 1:] @ b
    net, solo = hed - .0005, X[:, 0] - .0005
    info, crit = basic(net, hed - .0010, 6)
    use = [m for m in ms[1:] if per[0] <= m <= per[1]]
    crit['5_REM_solo>0'] = solo.mean() > 0
    crit['6_peor<=12_medias_y_caida>-35%'] = solo.mean() > 0 and -solo.min() <= 12 * solo.mean() and dd(solo) > -.35
    info.update(betas=[float(x) for x in b], solo=float(solo.mean()), solo_ci=ci(solo, 6), solo_caida=dd(solo), solo_peor=float(solo.min()),
                solo_peor_en=use[int(solo.argmin())], cubierto_caida=dd(net), solo_por_anio=group(use, solo, lambda m: m[:4]),
                cubierto_por_anio=group(use, net, lambda m: m[:4]))
    return use, info, crit


# ---------- P151
def window(days, y, m):
    """Última rueda hasta el 15 del mes m y última rueda del mes siguiente."""
    y2, m2 = (y, m + 1) if m < 12 else (y + 1, 1)
    last = dt.date(y2 + (m2 == 12), m2 % 12 + 1, 1).isoformat()
    return days[bisect.bisect_right(days, f'{y}-{m:02d}-15') - 1], days[bisect.bisect_left(days, last) - 1]


def p151(per, _disc, F=None, bench=None, mub=None, rf=None):
    if F is None:
        lst = json.load(open(os.path.join(ROOT, '.cache_p136', '_lista.json')))
        F = {t: {k: v[1] for k, v in load('p136', t)['px'].items()} for t, kind in lst.items() if kind == 'municipales'}
        bench, mub = load('p151', 'VWLTX'), load('p151', 'MUB')
    rf = rf or bill()
    days = sorted(set(bench) & set(load('p151', 'SPY'))) if mub else sorted(bench)

    def one(y, m):
        a, b = window(days, y, m)
        r = [f[b] / f[a] - 1 for f in F.values() if a in f and b in f]
        return float(np.mean(r)), bench[b] / bench[a] - 1, len(r), a, b
    ys = list(range(per[0], per[1] + 1))
    W = [one(y, 12) for y in ys]
    fund, ben = np.array([w[0] for w in W]), np.array([w[1] for w in W])
    gross = fund - ben
    net, h = gross - .003, len(ys) // 2
    P = np.array([[(lambda o: o[0] - o[1])(one(y, m)) for m in range(2, 11)] for y in ys])
    rng = np.random.default_rng(SEED)
    sim = P[np.arange(len(ys)), rng.integers(0, 9, (10000, len(ys)))].mean(1)
    letra = np.array([accrue(rf, D(w[3]), D(w[4])) for w in W])
    piece, mit = fund - letra - .003, [float(net[:h].mean()), float(net[h:].mean())]
    crit = {'1_neto>0': net.mean() > 0, '2_bruto>p95_control': gross.mean() > np.quantile(sim, .95), '3_dos_mitades>0': min(mit) > 0,
            '4_pesimista>0': (gross - .006).mean() > 0, '5_>=70%_anios': (net > 0).mean() >= .7,
            '6_sin_el_mejor>0': np.sort(net)[:-1].mean() > 0, '7_menos_letra>0': piece.mean() > 0}
    info = dict(neto=float(net.mean()), bruto=float(gross.mean()), control_media=float(P.mean()), control_p95=float(np.quantile(sim, .95)),
                p_control=float((sim >= gross.mean()).mean()), mitades=mit, pesimista=float((gross - .006).mean()),
                anios_ganados=float((net > 0).mean()), sin_el_mejor=float(np.sort(net)[:-1].mean()), fondos_menos_letra=float(piece.mean()),
                peor_anio_menos_letra=float(piece.min()), usd_por_anio_cada_1000=float(piece.mean() * 1000),
                fondos=[w[2] for w in W], por_anio={str(y): float(v) for y, v in zip(ys, net)},
                menos_letra_por_anio={str(y): float(v) for y, v in zip(ys, piece)})
    if mub:
        q = [fund[i] - (mub[W[i][4]] / mub[W[i][3]] - 1) - .003 for i in range(len(ys)) if W[i][3] in mub]
        info['neto_contra_MUB'] = float(np.mean(q))
    return [str(y) for y in ys], info, crit


# ---------- P152
def ms(d):
    return int(dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp() * 1000)


def leg(d, a, b, cost, always=False):
    """Corre la regla de P15 en [a, b); la señal puede usar los 7 días previos de funding."""
    lo, hi = ms(a), ms(b)
    cut = {k: [x for x in v if lo - (p15.WINDOW_MS + p15.P8H if k == 'funding' else 0) <= x[0] < hi] for k, v in d.items()}
    grid = list(range(lo, hi, p15.P8H))
    old, p15.RT_COST = p15.RT_COST, cost
    try:
        r, comp, tot = p15.simulate(cut, grid, always_in=always)
    finally:
        p15.RT_COST = old
    r[0] += tot - r.sum()   # si entra en el primer período, `simulate` deja el costo de entrada fuera de los retornos
    return grid, r, comp


def p152(per, _disc, X=None, rf=None):
    real = X is None
    X, rf = X or load('p152', 'PAXG'), rf or bill()
    base = p15.RT_COST
    grid, r, comp = leg(X['bin'], *per, base)
    _, rp, _ = leg(X['bin'], *per, 2 * base)
    f = np.array([rf(dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).date()) / 1095 for t in grid[:-1]])
    Y = lambda v: float(v * 1095)  # noqa: E731
    info, crit = basic(r - f, rp - f, 90)
    info = {k: [Y(x) for x in v] if isinstance(v, list) else Y(v) for k, v in info.items()}
    crit['5_caida<3%'], crit['6_peor_8h>-1%'] = dd(r) > -.03, r.min() > -.01
    info.update(carry=Y(r.mean()), letra=Y(f.mean()), caida_max=dd(r), peor_8h=float(r.min()), periodos=len(r),
                **{f'nocional_{k}': float(v) for k, v in comp.items()})
    info['siempre_adentro'] = Y(leg(X['bin'], *per, base, True)[1].mean())
    day = lambda t: dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime('%Y-%m-%d')  # noqa: E731
    mo = group([day(t)[:7] for t in grid[:-1]], r, str)
    info['por_mes'] = mo
    if per[0] >= '2026':
        g, h, c = leg(dict(X['hl'], spot=X['bin']['spot']), '2025-04-14', per[1], .0037)
        fh = np.array([rf(dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).date()) / 1095 for t in g[:-1]])
        info.update(hl_neto=Y((h - fh).mean()), hl_carry=Y(h.mean()), hl_ci=[Y(x) for x in ci(h - fh, 90)], hl_caida=dd(h))
        crit['7_Hyperliquid>0'] = (h - fh).mean() > 0
    if real:
        v = [x[1] for x in X['vol']['spot'] if ms(per[0]) <= x[0] < ms(per[1])]
        info['volumen_spot_mediano_8h_usd'] = float(np.median(v))
        old = json.load(open(os.path.join(ROOT, 'docs', 'cartera_combinada_resultado.json'), encoding='utf-8'))['mensual']['P15 Binance']
        ks = [m for m in mo if m in old]
        if len(ks) > 3 and np.std([mo[m] for m in ks]) > 0:
            info['corr_mensual_P15'] = float(np.corrcoef([mo[m] for m in ks], [old[m] for m in ks])[0, 1])
    return [day(t) for t in grid[:-1]], info, crit


def selftest():
    rng, ok = np.random.default_rng(5), []
    rf = lambda _d: .04  # noqa: E731
    d0 = dt.date(2003, 1, 1)
    days = [d for d in (d0 + dt.timedelta(days=i) for i in range(4800)) if d.weekday() < 5]
    iso, n = [d.isoformat() for d in days], len(days)
    path = lambda x: dict(zip(iso, np.cumprod(1 + x)))  # noqa: E731
    dec = np.array([(d.month == 12 and d.day > 15) or d.month == 1 for d in days])
    for prem in (0, 1):
        s, i, h = rng.normal(.0003, .01, n), rng.normal(.0001, .004, n), rng.normal(.0001, .003, n)
        rem = .5 * s + .5 * i + .00016 * .5 + rng.normal(0, .002, n) + (.0010 if prem else -.0002)
        _, inf, c = p150(CFG['p150']['disc'], CFG['p150']['disc'], {'REM': path(rem), 'SPY': path(s), 'IEF': path(i), 'HYG': path(h)}, rf)
        print('p150 premio', prem, f"neto {inf['neto']:+.3%}", 'PASA' if all(c.values()) else 'NO PASA')
        ok.append(bool(all(c.values())) == bool(prem))
        b = rng.normal(.00015, .002, n)
        F = {k: path(b + rng.normal(0, .004, n) + prem * dec * .0012) for k in range(20)}
        _, inf, c = p151(CFG['p151']['disc'], None, F, path(b), None, rf)
        print('p151 premio', prem, f"neto {inf['neto']:+.3%} p {inf['p_control']:.3f}", 'PASA' if all(c.values()) else 'NO PASA')
        ok.append(bool(all(c.values())) == bool(prem))
        t = range(ms('2025-03-20'), ms('2026-04-02'), p15.P8H)
        X = {'bin': dict(funding=[(x, .0001 if prem else .00002) for x in t], spot=[(x, 100.) for x in t], perp=[(x, 100.) for x in t])}
        q = CFG['p152']['disc']
        g, r, _ = leg(X['bin'], *q, .0038)
        m = len(g) - 1
        want = (m * .0001 - .0038) / 2 if prem else 0
        print('p152 premio', prem, f'total {r.sum():.6f} esperado {want:.6f}')
        ok.append(abs(r.sum() - want) < 1.01e-4)
    ok.append(window(iso, 2003, 12) == ('2003-12-15', '2004-01-30'))
    print('SELFTEST', 'OK' if all(ok) else f'FALLA {ok}')
    sys.exit(0 if all(ok) else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('which', choices=sorted(CFG) + ['selftest'])
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    if a.which == 'selftest':
        selftest()
    cf = CFG[a.which]
    out = os.path.join(ROOT, 'docs', cf['out'])
    guard(a.reserved, out)
    use, info, crit = globals()[a.which](cf['res'] if a.reserved else cf['disc'], cf['disc'])
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in cf['keep']}
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== {a.which.upper()} {tag}: {len(use)} períodos ({use[0]} -> {use[-1]})')
    f = lambda v: f'{v:+.5f}' if isinstance(v, float) else str(v)  # noqa: E731
    for k, v in info.items():
        print(f'  {k}: ' + (' '.join(map(f, v)) if isinstance(v, list) else
                            ' '.join(f'{y} {x:+.4f}' for y, x in v.items()) if isinstance(v, dict) else f(v)))
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> {a.which.upper()} {tag}: {"PASA" if ok else "NO PASA"}')
    json.dump(dict(periodo=[use[0], use[-1]], **info, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=cf['doc']),
              open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
