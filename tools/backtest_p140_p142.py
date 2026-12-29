"""P140 (acciones baratas contra caras), P141 (TIP cubierto con IEF y DBC) y P142 (carry de P15 prestando la moneda en Bitfinex).

Criterios declarados antes de medir: docs/p140_valor_acciones_criterio.md (9508ae2), docs/p141_bonos_inflacion_criterio.md (d0b0179),
docs/p142_carry_prestando_criterio.md (6e14ff7).
Read-only: sin MT5, no toca la DB. Datos: tools/fetch_p140_p142_cache.py, .cache_p15/ y .cache_p50/dtb3.json.

  python tools/backtest_p140_p142.py p140|p141|p142 [--reserved]
  python tools/backtest_p140_p142.py selftest
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import backtest_p15_funding as p15  # noqa: E402
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p80_prestamo_bitfinex import tbill  # noqa: E402
from backtest_p108_angeles_caidos import bootci  # noqa: E402
from backtest_p116_p118_premios_etf import excess, mdd, ols, sh  # noqa: E402
from backtest_p137_p139 import basic, by_year  # noqa: E402

SEED, CAP = 20261229, 0.003
CFG = {'p140': dict(disc=('2000-09', '2012-12'), res=('2013-01', '2026-11'), doc='docs/p140_valor_acciones_criterio.md (9508ae2)',
                    out='p140_valor_acciones_resultado.json', keep='127'),
       'p141': dict(disc=('2006-03', '2014-12'), res=('2015-01', '2026-11'), doc='docs/p141_bonos_inflacion_criterio.md (d0b0179)',
                    out='p141_bonos_inflacion_resultado.json', keep='125'),
       'p142': dict(disc=('2019-11-27', '2023-04-01'), res=('2023-04-01', '2026-10-22'), doc='docs/p142_carry_prestando_criterio.md (6e14ff7)',
                    out='p142_carry_prestando_resultado.json', keep='125')}


def picker(ex, per, disc):
    sel = lambda p: [m for m in sorted(ex) if p[0] <= m <= p[1]]  # noqa: E731
    return sel(disc), sel(per), lambda t, ms: np.array([ex[m][t] for m in ms])


def p140(per, disc, ex=None):
    dm, ms, g = picker(ex or excess('p140', ('IWD', 'IWF', 'IWN', 'IWO', 'SPY')), per, disc)
    big, small = (lambda q: g('IWD', q) - g('IWF', q)), (lambda q: g('IWN', q) - g('IWO', q))
    legs, betas = [], []
    for f in (big, small):
        b = ols(f(dm), [g('SPY', dm)])[1]
        betas.append(float(b))
        legs.append(f(ms) - b * g('SPY', ms) - .0005)
    net = (legs[0] + legs[1]) / 2
    info, crit = basic(net, net - .0010)
    late = np.array([m > '2002-12' for m in ms])
    crit['5_grandes_y_chicas>0'] = legs[0].mean() > 0 and legs[1].mean() > 0
    crit['6_sin_puntocom>0'] = net[late].mean() > 0
    crit['7_caida>-20%'] = mdd(net) > -.20
    lo = g('IWD', ms) - g('SPY', ms)
    info.update(grandes=float(legs[0].mean()), chicas=float(legs[1].mean()), betas=betas, sin_puntocom=float(net[late].mean()),
                sharpe=sh(net), peor=float(net.min()), peor_en=ms[int(net.argmin())], caida_max=mdd(net),
                iwd_menos_spy=float(lo.mean()), iwd_menos_spy_sin_puntocom=float(lo[late].mean()), por_anio=by_year(ms, net))
    return ms, info, crit


def p141(per, disc, ex=None):
    dm, ms, g = picker(ex or excess('p141', ('TIP', 'IEF', 'DBC', 'SPY')), per, disc)

    def alpha(hs):
        b = ols(g('TIP', dm), [g(h, dm) for h in hs])[1:]
        return b, g('TIP', ms) - sum(k * g(h, ms) for k, h in zip(b, hs))
    b, a = alpha(('IEF', 'DBC'))
    _, a3 = alpha(('IEF', 'DBC', 'SPY'))
    net = a - .0005
    info, crit = basic(net, a - .0010)
    crit['5_caida>-10%'] = mdd(net) > -.10
    crit['6_alfa_con_SPY>0'] = a3.mean() - .0005 > 0
    x = g('TIP', ms)
    info.update(alfa_con_spy=float(a3.mean() - .0005), betas=[float(k) for k in b], sharpe=sh(net), peor=float(net.min()),
                peor_en=ms[int(net.argmin())], caida_max=mdd(net), tip_sin_cubrir=float(x.mean()), tip_caida=mdd(x), por_anio=by_year(ms, net))
    return ms, info, crit


# ---------- P142
def day(t):
    return dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).date()


def lend(d, grid, rate, util, fee, carry, extra, comp):
    """Interés de la moneda por período, sobre el capital, reconstruyendo la posición de P15 (tiene que coincidir con `comp`)."""
    st, pp = dict(d['spot']), dict(d['perp'])
    ft = np.array([x[0] for x in d['funding']], dtype=np.int64)
    cs = np.r_[0.0, np.cumsum([x[1] for x in d['funding']])]
    out, ref, n_in, n_reb, last = np.zeros(len(grid) - 1), None, 0, 0, 0.0
    for k, t in enumerate(grid):
        cost = 0.0
        if t in st and t in pp:
            s = st[t]
            sig = None
            if ft[0] <= t - p15.WINDOW_MS:
                sig = (cs[np.searchsorted(ft, t, 'left')] - cs[np.searchsorted(ft, t - p15.WINDOW_MS, 'left')]) / 21.0
            if ref is None and sig is not None and sig >= p15.ENTER:
                ref, n_in, cost = s, n_in + 1, extra
            elif ref is not None and sig is not None and sig < p15.EXIT:
                ref = None
            elif ref is not None and (s / ref >= p15.REBAL or s / ref <= 1 / p15.REBAL):
                ref, n_reb, cost = s, n_reb + 1, extra
        r = rate.get(day(t))
        if r is None:
            r = last if carry else 0.0
        else:
            last = r
        if k < len(out) and ref is not None:
            out[k] = (min(r, CAP) * util * (1 - fee) / 3 * st.get(t, ref) / ref - cost) / p15.CAPITAL
    assert (n_in, n_reb) == (comp['trades'], comp['rebal']), f'posición distinta a P15: {(n_in, n_reb)} vs {comp}'
    return out


def rates142(c):
    raw = json.load(open(os.path.join(ROOT, '.cache_p142', f'f{c.lower()}_a30_p2_p30.json')))
    return {day(x[0]): float(x[2]) for x in raw}


def p142(per, _disc, data=None):
    ms_of = lambda s: int(dt.datetime.fromisoformat(s + 'T00:00+00:00').timestamp() * 1000)  # noqa: E731
    lo, hi = ms_of(per[0]), ms_of(per[1])
    full = np.arange(ms_of(CFG['p142']['disc'][0]), hi, p15.P8H, dtype=np.int64).tolist()
    coins = data or {c: (p15.load(c), rates142(c)) for c in ('BTC', 'ETH')}
    base, inc, pes, mean_rate = [], [], [], {}
    for c, (d, rate) in coins.items():
        r, comp, _ = p15.simulate(d, full)
        base.append(r)
        inc.append(lend(d, full, rate, 1.0, .15, True, 0.0, comp))
        pes.append(lend(d, full, rate, .70, .18, False, .002, comp))
        v = [x for k, x in rate.items() if day(lo) <= k < day(hi)]
        mean_rate[c] = float(np.mean(v) * 365)
        mean_rate[c + '_mediana'] = float(np.median(v) * 365)
    tb = tbill()
    use = np.array([lo <= t for t in full[:-1]])
    t = [x for x in full[:-1] if x >= lo]
    rf = np.array([tb(day(x)) / p15.PER_YEAR for x in t])
    b, i, q = (np.mean(x, 0)[use] for x in (base, inc, pes))
    prem = b + i - rf
    h, Y = len(prem) // 2, p15.PER_YEAR
    bs = p15.block_boot(prem, np.random.default_rng(SEED)) * Y
    ci = [float(bs[int(.025 * p15.BOOT)]), float(bs[int(.975 * p15.BOOT)])]
    ann = lambda x: float(x.mean() * Y)  # noqa: E731
    crit = {'1_premio>0': ann(prem) > 0, '2_CI_inf>0': ci[0] > 0, '3_dos_mitades>0': ann(prem[:h]) > 0 and ann(prem[h:]) > 0,
            '4_pesimista>0': ann(b + q - rf) > 0, '5_prestamo>=0,50%/año': ann(i) >= .005}
    yr = np.array([day(x).year for x in t])
    info = dict(premio=ann(prem), ci=ci, mitades=[ann(prem[:h]), ann(prem[h:])], pesimista=ann(b + q - rf), carry_solo=ann(b),
                suma_prestamo=ann(i), letra=ann(rf), caida_max=mdd(b + i), **{f'tasa_{k}': v for k, v in mean_rate.items()},
                por_anio={str(y): ann((b + i)[yr == y]) for y in sorted(set(yr))},
                prestamo_por_anio={str(y): ann(i[yr == y]) for y in sorted(set(yr))},
                letra_por_anio={str(y): ann(rf[yr == y]) for y in sorted(set(yr))})
    return [day(x).isoformat() for x in t], info, crit


def selftest():
    rng, ok = np.random.default_rng(7), []
    ms = [f'{y}-{m:02d}' for y in range(2000, 2013) for m in range(1, 13)]
    for prem in (0, .006):
        ex = {}
        for m in ms:
            s, e = rng.normal(.005, .04), rng.normal(0, .01, 6)
            ex[m] = dict(SPY=s, IWF=1.2 * s + e[0], IWO=1.3 * s + e[1], IWD=.9 * s + e[2] + prem, IWN=s + e[3] + prem, IEF=e[4], DBC=4 * e[5],
                         TIP=.8 * e[4] + .4 * e[5] + rng.normal(0, .005) + prem / 2)
        for n, f in (('P140', p140), ('P141', p141)):
            _, info, crit = f(('2000-09', '2012-12'), ('2000-09', '2012-12'), ex)
            print(n, 'premio', prem, f"neto {info['neto']:+.3%}", 'PASA' if all(crit.values()) else 'NO PASA')
            ok.append(bool(all(crit.values())) == (prem > 0))
    # P142: tasa constante r todos los días => suma r*365*0,85/2 mientras está adentro con precio fijo
    t0 = int(dt.datetime(2019, 11, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    T = [t0 + k * p15.P8H for k in range(4200)]
    d = dict(funding=[(t, .0001) for t in T], spot=[(t, 100.0) for t in T], perp=[(t, 100.0) for t in T])
    for r in (0.0, .0001):
        _, info, _ = p142(('2019-11-27', '2023-04-01'), None, {'X': (d, {day(t): r for t in T})})
        want = r * 365 * .85 / 2
        print('P142 tasa', r, f"suma {info['suma_prestamo']:.4%} esperado {want:.4%} carry {info['carry_solo']:.3%}")
        ok.append(abs(info['suma_prestamo'] - want) < 1e-5)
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
    print(f'== {a.which.upper()} {tag}: {len(ms)} períodos ({ms[0]} -> {ms[-1]})')
    f = lambda v: f'{v:+.5f}' if isinstance(v, float) else v  # noqa: E731
    for k, v in info.items():
        print(f'  {k}: ' + (str([f(x) for x in v]) if isinstance(v, list) else
                            ' '.join(f'{y} {x:+.4f}' for y, x in v.items()) if isinstance(v, dict) else str(f(v))))
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> {a.which.upper()} {tag}: {"PASA" if ok else "NO PASA"}')
    json.dump(dict(periodo=[ms[0], ms[-1]], **info, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=cf['doc']),
              open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
