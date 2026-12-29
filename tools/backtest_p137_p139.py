"""P137 (SPY en la semana de vencimiento de opciones), P138 (varianza vendida en oro y petróleo) y P139 (JAAA contra la letra).

Criterios declarados antes de medir: docs/p137_semana_vencimiento_criterio.md (759d1c8),
docs/p138_volatilidad_oro_petroleo_criterio.md (8b38aa4), docs/p139_clo_aaa_criterio.md (e78b5f8).
Read-only: sin MT5, no toca la DB. Datos: .cache_p137/ .cache_p138/ .cache_p139/ (Yahoo), .cache_p50/dtb3.json.

  python tools/backtest_p137_p139.py p137|p138|p139 [--reserved]
  python tools/backtest_p137_p139.py selftest
"""
import argparse
import bisect
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p89_sentimiento_michigan import step  # noqa: E402
from backtest_p108_angeles_caidos import bootci  # noqa: E402
from backtest_p116_p118_premios_etf import excess, mdd, ols, sh  # noqa: E402

SEED, REPS = 20261228, 1000
CFG = {'p137': dict(disc=('1993-03', '2009-12'), res=('2010-01', '2026-11'), doc='docs/p137_semana_vencimiento_criterio.md (759d1c8)',
                    out='p137_semana_vencimiento_resultado.json', keep='125'),
       'p138': dict(disc=('2008-07', '2016-12'), res=('2017-01', '2026-11'), doc='docs/p138_volatilidad_oro_petroleo_criterio.md (8b38aa4)',
                    out='p138_volatilidad_oro_petroleo_resultado.json', keep='1267'),
       'p139': dict(disc=('2020-11', '2023-12'), res=('2024-01', '2026-11'), doc='docs/p139_clo_aaa_criterio.md (e78b5f8)',
                    out='p139_clo_aaa_resultado.json', keep='1256')}


def load(which, *tk):
    return [json.load(open(os.path.join(ROOT, f'.cache_{which}', f'{t}.json'))) for t in tk]


def rate():
    return step(os.path.join(ROOT, '.cache_p50', 'dtb3.json'), 0.01)


def basic(net, pes):
    h = len(net) // 2
    ci = bootci(net, np.random.default_rng(SEED))
    info = dict(meses=len(net), neto=float(net.mean()), ci=list(ci), mitades=[float(net[:h].mean()), float(net[h:].mean())],
                pesimista=float(pes.mean()))
    crit = {'1_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0,
            '4_pesimista>0': pes.mean() > 0}
    return info, crit


def by_year(ms, x):
    ys = sorted({m[:4] for m in ms})
    return {y: float(np.sum([v for m, v in zip(ms, x) if m[:4] == y])) for y in ys}


# ---------- P137
def fridays(m):
    d = dt.date(int(m[:4]), int(m[5:7]), 1)
    d += dt.timedelta(days=(4 - d.weekday()) % 7)
    out = []
    while d.month == int(m[5:7]):
        out.append(d)
        d += dt.timedelta(days=7)
    return out


def week_excess(px, cal, days, f, rf):
    """Exceso sobre la letra entre la última rueda <= f-7 y la última <= f."""
    a = bisect.bisect_right(days, f - dt.timedelta(days=7)) - 1
    b = bisect.bisect_right(days, f) - 1
    if a < 0 or a == b:
        return np.nan
    return px[cal[b]] / px[cal[a]] - 1 - rf(days[a]) * (days[b] - days[a]).days / 360


def p137(per, _dm, px=None, rf=None):
    px, rf = px or load('p137', 'SPY')[0], rf or rate()
    cal = sorted(px)
    days = [dt.date.fromisoformat(k) for k in cal]
    ms = [m for m in sorted({k[:7] for k in cal}) if per[0] <= m <= per[1]]
    W = [[week_excess(px, cal, days, f, rf) for f in fridays(m)] for m in ms]
    gross = np.array([w[2] for w in W])
    assert not np.isnan(gross).any()
    rng = np.random.default_rng(SEED)
    oth = [np.array([x for i, x in enumerate(w) if i != 2 and not np.isnan(x)]) for w in W]
    rnd = np.mean([rng.choice(o, REPS) for o in oth], 0)
    p95 = float(np.percentile(rnd, 95))
    net = gross - .0004
    info, crit = basic(net, gross - .0010)
    crit['5_bruto>p95_azar'] = gross.mean() > p95
    info.update(bruto=float(gross.mean()), azar_mediana=float(np.median(rnd)), azar_p95=p95, ganadas=float((net > 0).mean()),
                peor=float(net.min()), caida_max=mdd(net),
                por_viernes=[float(np.nanmean([w[i] for w in W if len(w) > i])) for i in range(5)], por_anio=by_year(ms, net))
    return ms, info, crit


# ---------- P138
def short_var(iv, px, cost):
    """{mes de cierre: (K²−RV²)/2K en puntos}, vendiendo en la última rueda de cada mes."""
    cal = sorted(set(iv) & set(px))
    lr = np.diff(np.log([px[k] for k in cal]))
    U = [i for i in range(len(cal) - 1) if cal[i][:7] != cal[i + 1][:7]]
    out = {}
    for u, x in zip(U[:-1], U[1:]):
        k, rv2 = iv[cal[u]] - cost, 252 * np.mean(lr[u:x] ** 2) * 1e4
        out[cal[x][:7]] = (k * k - rv2) / (2 * k)
    return out


def p138(per, _dm, data=None):
    gvz, ovx, vix, gld, uso, spy = data or load('p138', '^GVZ', '^OVX', '^VIX', 'GLD', 'USO', 'SPY')
    S = lambda c: [short_var(i, p, c) for i, p in ((gvz, gld), (ovx, uso), (vix, spy))]  # noqa: E731
    g, o, s = S(1)
    gp, op, _ = S(2)
    ms = [m for m in sorted(set(g) & set(o) & set(s)) if per[0] <= m <= per[1]]
    v = lambda d: np.array([d[m] for m in ms])  # noqa: E731
    net = (v(g) + v(o)) / 2
    info, crit = basic(net, (v(gp) + v(op)) / 2)
    b = ols(net, [v(s)])
    crit['5_oro_y_petroleo>0'] = v(g).mean() > 0 and v(o).mean() > 0
    crit['6_alfa_sobre_SP>0'] = b[0] > 0
    crit['7_peor_mes<=12_medias'] = net.mean() > 0 and -net.min() <= 12 * net.mean()
    info.update(oro=float(v(g).mean()), petroleo=float(v(o).mean()), sp500=float(v(s).mean()), alfa_sp=float(b[0]), beta_sp=float(b[1]),
                corr_sp=float(np.corrcoef(net, v(s))[0, 1]), ganados=float((net > 0).mean()), peor=float(net.min()),
                peor_en=ms[int(net.argmin())], peor_oro=float(v(g).min()), peor_petroleo=float(v(o).min()),
                meses_para_recuperar=float(-net.min() / net.mean()), por_anio=by_year(ms, net))
    return ms, info, crit


# ---------- P139
def p139(per, disc):
    ex = excess('p139', ('JAAA', 'SPY', 'HYG'))
    sel = lambda p: [m for m in sorted(ex) if p[0] <= m <= p[1]]  # noqa: E731
    g = lambda t, ms: np.array([ex[m][t] for m in ms])  # noqa: E731
    dm, ms = sel(disc), sel(per)
    b = ols(g('JAAA', dm), [g('SPY', dm), g('HYG', dm)])[1:]
    x = g('JAAA', ms)
    net = x - .0005
    alpha = net - b[0] * g('SPY', ms) - b[1] * g('HYG', ms)
    info, crit = basic(net, x - .0010)
    crit['5_alfa>0'] = alpha.mean() > 0
    crit['6_caida>-5%'] = mdd(net) > -.05
    info.update(bruto=float(x.mean()), alfa=float(alpha.mean()), alfa_ci=list(bootci(alpha, np.random.default_rng(SEED))),
                betas=[float(k) for k in b], sharpe=sh(net), peor=float(net.min()), peor_en=ms[int(net.argmin())], caida_max=mdd(net),
                exceso_hyg=float(g('HYG', ms).mean()), por_anio=by_year(ms, net))
    return ms, info, crit


def selftest():
    rng = np.random.default_rng(5)
    days = [d for d in (dt.date(1993, 1, 4) + dt.timedelta(days=i) for i in range(6200)) if d.weekday() < 5]
    ok = [fridays('2026-05')[2] == dt.date(2026, 5, 15), len(fridays('2026-05')) == 5]
    for drift in (0, .0025):
        r = rng.normal(0, .008, len(days))
        for i, d in enumerate(days):
            f = fridays(d.isoformat()[:7])[2]
            if f - dt.timedelta(days=7) < d <= f:
                r[i] += drift
        px = dict(zip([d.isoformat() for d in days], np.exp(np.cumsum(r))))
        _, info, crit = p137(('1993-03', '2009-11'), None, px, lambda _d: 0.0)
        print('P137 deriva', drift, f"neto {info['neto']:+.3%}", crit)
        ok.append(bool(all(crit.values())) == (drift > 0))
    keys = [d.isoformat() for d in days if d.year >= 2004]
    for iv in (30, 36):  # volatilidad realizada 30: justa (pierde el costo) y cara (debe pasar)
        P = [dict(zip(keys, np.exp(np.cumsum(rng.normal(0, .30 / 252 ** .5, len(keys)))))) for _ in range(3)]
        V = [dict.fromkeys(keys, x) for x in (iv, iv, 30)]
        _, info, crit = p138(('2004-03', '2009-11'), None, (V[0], V[1], V[2], *P))
        print('P138 implícita', iv, f"neto {info['neto']:+.2f}", crit)
        ok.append(bool(all(crit.values())) == (iv == 36))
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
