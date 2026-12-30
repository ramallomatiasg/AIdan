"""P143 (cóndor de hierro CNDR), P145 (MINT contra la letra) y P146 (bonos cortos apalancados contra largos).

Criterios declarados antes de medir: docs/p143_condor_sp500_criterio.md (879520c), docs/p145_ultracorta_criterio.md (fb63173),
docs/p146_bonos_cortos_criterio.md (a876a54).
Read-only: sin MT5, no toca la DB. Datos: tools/fetch_p143_p146_cache.py y .cache_p50/dtb3.json.

  python tools/backtest_p143_p146.py p143|p145|p146 [--reserved]
  python tools/backtest_p143_p146.py selftest
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p116_p118_premios_etf import excess, mdd, ols, sh  # noqa: E402
from backtest_p137_p139 import basic, by_year, rate  # noqa: E402

CFG = {'p143': dict(disc=('1990-01', '2008-12'), res=('2009-01', '2026-11'), doc='docs/p143_condor_sp500_criterio.md (879520c)',
                    out='p143_condor_sp500_resultado.json', keep='1256'),
       'p145': dict(disc=('2010-01', '2017-12'), res=('2018-01', '2026-11'), doc='docs/p145_ultracorta_criterio.md (fb63173)',
                    out='p145_ultracorta_resultado.json', keep='1256'),
       'p146': dict(disc=('1979-07', '2002-12'), res=('2003-01', '2026-11'), doc='docs/p146_bonos_cortos_criterio.md (a876a54)',
                    out='p146_bonos_cortos_resultado.json', keep='12467')}
WIN, CAP = 36, 6.0


def sel(ex, p):
    return [m for m in sorted(ex) if p[0] <= m <= p[1]]


def hedged(ex, per, disc, lead, hs, cost, pess):
    g = lambda t, ms: np.array([ex[m][t] for m in ms])  # noqa: E731
    dm, ms = sel(ex, disc), sel(ex, per)
    b = ols(g(lead, dm), [g(h, dm) for h in hs])[1:]
    x = g(lead, ms)
    net = x - cost
    alpha = net - sum(k * g(h, ms) for k, h in zip(b, hs))
    info, crit = basic(net, x - pess)
    crit['5_alfa>0'] = alpha.mean() > 0
    info.update(bruto=float(x.mean()), alfa=float(alpha.mean()), betas=[float(k) for k in b], sharpe=sh(net), peor=float(net.min()),
                peor_en=ms[int(net.argmin())], caida_max=mdd(net), por_anio=by_year(ms, net))
    return ms, net, info, crit


def p143(per, disc, ex=None):
    ms, net, info, crit = hedged(ex or excess('p143', ('CNDR', '^SP500TR')), per, disc, 'CNDR', ('^SP500TR',), .0010, .0020)
    crit['6_peor_mes<=12_medias'] = net.mean() > 0 and -net.min() <= 12 * net.mean()
    info['meses_para_recuperar'] = float(-net.min() / net.mean())
    return ms, info, crit


def p145(per, disc, ex=None):
    ms, net, info, crit = hedged(ex or excess('p145', ('MINT', 'SPY', 'HYG')), per, disc, 'MINT', ('SPY', 'HYG'), .0002, .0005)
    crit['6_caida>-3%'] = mdd(net) > -.03
    info['usd_por_anio_cada_1000'] = float(net.mean() * 12000)
    return ms, info, crit


# ---------- P146
def bond_ret(y0, y1, years, h=1 / 12):
    """Retorno de h años de un bono a la par (cupón semestral y0), valuado al final al rendimiento y1 (precio con interés corrido)."""
    t = np.arange(1, int(years * 2) + 1) / 2 - h
    v = (1 + y1 / 2) ** (-2 * t)
    return float((y0 / 2 * v).sum() + v[-1] - 1)


def monthly_bonds(Y, rf):
    days = sorted(set.intersection(*(set(y) for y in Y.values())))
    me = {}
    for k in days:
        me[k[:7]] = k
    ms = sorted(me)
    out = {}
    for a, b in zip(ms[:-1], ms[1:]):
        r = rf(dt.date.fromisoformat(me[a])) / 12
        y = lambda n: Y[n][me[b]] / 100  # noqa: E731,B023
        y2, y10 = y(2) - (y(2) - y(1)) / 12, y(10) - (y(10) - y(7)) / 36
        out[b] = (bond_ret(Y[2][me[a]] / 100, y2, 2) - r, bond_ret(Y[10][me[a]] / 100, y10, 10) - r)
    return out


def bab(R):
    """{mes: (neto, pesimista, L, exceso10)} con la razón de volatilidad de los WIN meses previos."""
    ms = sorted(R)
    A = np.array([R[m] for m in ms])
    out = {}
    for i in range(WIN, len(ms)):
        s = A[i - WIN:i].std(0, ddof=1)
        L = min(CAP, s[1] / s[0])
        g = L * A[i, 0] - A[i, 1]
        out[ms[i]] = (g - (L - 1) * .003 / 12 - .0002, g - (L - 1) * .01 / 12 - .0005, L, A[i, 1])
    return out


def p146(per, _disc, R=None):
    synth = R is not None
    if not synth:
        c = os.path.join(ROOT, '.cache_p146')
        R = monthly_bonds({n: json.load(open(os.path.join(c, f'DGS{n}.json'))) for n in (1, 2, 7, 10)}, rate())
    B = bab(R)
    ms = sel(B, per)
    net, pes, L, x10 = np.array([B[m] for m in ms]).T
    info, crit = basic(net, pes)
    b = ols(net, [x10])
    crit['5_alfa_sobre_10>0'] = b[0] > 0
    crit['6_caida>-20%'] = mdd(net) > -.20
    info.update(alfa=float(b[0]), beta10=float(b[1]), L_media=float(L.mean()), L_rango=[float(L.min()), float(L.max())], sharpe=sh(net),
                peor=float(net.min()), peor_en=ms[int(net.argmin())], caida_max=mdd(net), exceso2=float(np.mean([R[m][0] for m in ms])),
                exceso10=float(x10.mean()), por_anio=by_year(ms, net))
    if per[0] >= '2003' and not synth:
        E = bab({m: (v['SHY'], v['IEF']) for m, v in excess('p146', ('SHY', 'IEF')).items()})
        e = np.array([E[m][0] for m in sel(E, per)])
        info.update(neto_etf=float(e.mean()), meses_etf=len(e))
        crit['7_neto_ETF>0'] = e.mean() > 0
    return ms, info, crit


def selftest():
    rng, ok = np.random.default_rng(11), []
    r = bond_ret(.05, .05, 10)
    ok += [abs(r - ((1 + .025) ** (1 / 6) - 1)) < 1e-9, abs(bond_ret(.05, .06, 10) + .07) < .01]
    print('bono fijo', f'{r:.5%}', 'suba de 1 punto', f'{bond_ret(.05, .06, 10):.3%}')
    ms = [f'{y}-{m:02d}' for y in range(1976, 2018) for m in range(1, 13)]
    for prem in (0, 1):
        ex, R = {}, {}
        for m in ms:
            s, f = rng.normal(.005, .04), rng.normal(0, .02)
            ex[m] = {'CNDR': rng.normal(.0045 * prem, .008) + .03 * (s - .005), '^SP500TR': s, 'SPY': s, 'HYG': s / 2 + rng.normal(0, .01),
                     'MINT': rng.normal(.0008 * prem, .001)}
            R[m] = (f / 4 + rng.normal(0, .002) + .0015 * prem, f + rng.normal(0, .005))
        for n, fn, d in (('p143', p143, ex), ('p145', p145, ex), ('p146', p146, R)):
            q = CFG[n]['disc']
            _, info, crit = fn(q, q, d)
            print(n, 'premio', prem, f"neto {info['neto']:+.3%}", 'PASA' if all(crit.values()) else 'NO PASA')
            ok.append(bool(all(crit.values())) == bool(prem))
    # causalidad: cambiar un mes no altera los anteriores ni la razón L de ese mes
    k = ms[200]
    a, R2 = bab(R), dict(R)
    R2[k] = (.5, -.5)
    b = bab(R2)
    ok += [all(a[m] == b[m] for m in a if m < k), a[k][2] == b[k][2]]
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
    ms, info, crit = globals()[a.which](cf['res'] if a.reserved else cf['disc'], cf['disc'])
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in cf['keep']}
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== {a.which.upper()} {tag}: {len(ms)} meses ({ms[0]} -> {ms[-1]})')
    f = lambda v: f'{v:+.5f}' if isinstance(v, float) else v  # noqa: E731
    for k, v in info.items():
        print(f'  {k}: ' + (str([f(x) for x in v]) if isinstance(v, list) else
                            ' '.join(f'{y} {x:+.3f}' for y, x in v.items()) if isinstance(v, dict) else str(f(v))))
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> {a.which.upper()} {tag}: {"PASA" if ok else "NO PASA"}')
    json.dump(dict(periodo=[ms[0], ms[-1]], **info, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=cf['doc']),
              open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
