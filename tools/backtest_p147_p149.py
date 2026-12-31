"""P147 (vault LLP de Lighter), P148 (BOXX) y P149 (USFR) contra la letra.

Criterios declarados antes de medir: docs/p147_vault_lighter_criterio.md (d53fa8a), docs/p148_letra_sintetica_criterio.md (38657a3),
docs/p149_tasa_flotante_criterio.md (f867462).
Read-only: sin MT5, sin claves, no toca la DB. Datos: tools/fetch_p147_p149_cache.py.

  python tools/backtest_p147_p149.py p147|p148|p149 [--reserved]
  python tools/backtest_p147_p149.py selftest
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
from backtest_p116_p118_premios_etf import ols  # noqa: E402

SEED, BOOT = 20261230, 5000
CFG = {'p147': dict(disc=('2025-03-18', '2025-12-31'), res=('2026-01-02', '2026-12-29'), doc='docs/p147_vault_lighter_criterio.md (d53fa8a)',
                    out='p147_vault_lighter_resultado.json', keep='12567'),
       'p148': dict(disc=('2023-01', '2024-12'), res=('2025-01', '2026-11'), doc='docs/p148_letra_sintetica_criterio.md (38657a3)',
                    out='p148_letra_sintetica_resultado.json', keep='1256', etf='BOXX', cost=.0002, pess=.0004, blk=3, dd=-.005),
       'p149': dict(disc=('2014-03', '2019-12'), res=('2020-01', '2026-11'), doc='docs/p149_tasa_flotante_criterio.md (f867462)',
                    out='p149_tasa_flotante_resultado.json', keep='1256', etf='USFR', cost=.0001, pess=.0003, blk=6, dd=-.003)}


def load(p, n):
    return json.load(open(os.path.join(ROOT, f'.cache_{p}', f'{n}.json')))


def bill():
    """Rendimiento anual (base 365) de la letra a 91 días a partir de la tasa de descuento DTB3."""
    d = step(os.path.join(ROOT, '.cache_p148', 'DTB3.json'), .01)
    return lambda x: 365 * d(x) / (360 - 91 * d(x))


def accrue(rf, a, b):
    """Letra ganada entre las fechas a y b (a incluida, b no), por día calendario."""
    return sum(rf(a + dt.timedelta(days=i)) for i in range((b - a).days)) / 365


def ci(x, blk):
    rng, n = np.random.default_rng(SEED), len(x)
    st = rng.integers(0, n - blk + 1, (BOOT, int(np.ceil(n / blk))))
    ix = (st[:, :, None] + np.arange(blk)).reshape(BOOT, -1)[:, :n]
    return [float(v) for v in np.quantile(x[ix].mean(1), (.025, .975))]


def dd(x):
    eq = np.cumprod(1 + np.asarray(x))
    return float((eq / np.maximum.accumulate(np.r_[1, eq])[1:] - 1).min())


def basic(net, pes, blk):
    h, c = len(net) // 2, ci(net, blk)
    m = [float(net[:h].mean()), float(net[h:].mean())]
    return (dict(neto=float(net.mean()), ci=c, mitades=m, pesimista=float(pes.mean())),
            {'1_neto>0': net.mean() > 0, '2_CI_inf>0': c[0] > 0, '3_dos_mitades>0': min(m) > 0, '4_pesimista>0': pes.mean() > 0})


def group(ks, x, f):
    out = {}
    for k, v in zip(ks, x):
        out[f(k)] = out.get(f(k), 0) + float(v)
    return out


# ---------- P148 y P149
def etf(cf, per, disc, px=None, rf=None):
    px, rf = px or {t: load(cf['p'], t) for t in (cf['etf'], 'BIL', 'SPY')}, rf or bill()
    me = {}
    for k in sorted(set.intersection(*(set(v) for v in px.values()))):
        me[k[:7]] = k
    ms, D = sorted(me), {}
    for a, b in zip(ms[:-1], ms[1:]):
        f = accrue(rf, dt.date.fromisoformat(me[a]), dt.date.fromisoformat(me[b]))
        D[b] = [px[t][me[b]] / px[t][me[a]] - 1 - f for t in (cf['etf'], 'BIL', 'SPY')]
    sel = lambda p: [m for m in ms[1:] if p[0] <= m <= p[1]]  # noqa: E731
    use = sel(per)
    x, bil, spy = np.array([D[m] for m in use]).T
    net = x - cf['cost']
    info, crit = basic(net, x - cf['pess'], cf['blk'])
    beta = ols(*[(v[0], [v[1]]) for v in [np.array([[D[m][0], D[m][2]] for m in sel(disc)]).T]][0])[1]
    crit['5_contra_BIL>0'] = (x - bil).mean() > 0
    crit[f"6_caida>{cf['dd']:.1%}"] = dd(net) > cf['dd']
    info.update(bruto=float(x.mean()), contra_BIL=float((x - bil).mean()), BIL_contra_letra=float(bil.mean()), caida_max=dd(net),
                peor=float(net.min()), peor_en=use[int(net.argmin())], beta_SPY=float(beta), alfa=float((net - beta * spy).mean()),
                usd_por_anio_cada_1000=float(net.mean() * 12000), por_anio=group(use, net, lambda m: m[:4]))
    return use, info, crit


# ---------- P147
def vault(per, _disc, L=None, rf=None):
    real = L is None
    L, rf = L or load('p147', 'lighter'), rf or bill()
    p, one = L['llp'], dt.timedelta(days=1)
    ds = [d for d in sorted(p) if per[0] <= d <= per[1]]
    rows = []
    for d in ds:
        b = dt.date.fromisoformat(d)
        q = (b - one).isoformat()
        if q not in p:
            sys.exit(f'falta la cuota de {q}')
        rows.append((p[d] / p[q] - 1, rf(b - one) / 365))
    r, f = np.array(rows).T
    net = r - f - .01 / 365
    info, crit = basic(net, r - f - .03 / 365, 30)
    crit['5_caida>-5%'], crit['6_peor_dia>-2%'] = dd(r) > -.05, r.min() > -.02
    info = {k: [x * 365 for x in v] if isinstance(v, list) else v * 365 for k, v in info.items()}   # por año
    info.update(vault_bruto=float(r.mean() * 365), letra=float(f.mean() * 365), caida_max=dd(r), peor_dia=float(r.min()),
                peor_dia_en=ds[int(r.argmin())], dias_positivos=float((r > 0).mean()),
                por_trimestre=group(ds, net, lambda d: f'{d[:4]}T{(int(d[5:7]) + 2) // 3}'))
    if per[0] >= '2026':
        s, pp, fu = L['lit_spot'], L['lit_perp'], L['lit_funding']
        hed, bare, used = [], [], []
        for d, a, b in zip(ds, r, f):
            q = (dt.date.fromisoformat(d) - one).isoformat()
            if not all(k in m for m in (s, pp) for k in (d, q)) or d not in fu:
                continue
            v, cap = 100 * s[q], 1000 + 200 * s[q]
            ds_, dp = 100 * (s[d] - s[q]), 100 * (pp[d] - pp[q])
            c = b + .01 / 365
            hed.append((1000 * a + ds_ - dp + 100 * pp[q] * fu[d]) / cap - c)
            bare.append((1000 * a + ds_) / (1000 + v) - c)
            used.append(d)
        hed, bare = np.array(hed), np.array(bare)
        crit['7_armable>0'] = hed.mean() > 0
        info.update(armable=float(hed.mean() * 365), armable_ci=[x * 365 for x in ci(hed, 30)], armable_caida=dd(hed), dias_armable=len(hed),
                    capital_inicial=1000 + 200 * s[used[0]], funding_anual=float(np.mean([fu[d] for d in used]) * 365),
                    lit_sin_cubrir=float(bare.mean() * 365), lit_sin_cubrir_caida=dd(bare), lit_precio=[s[used[0]], s[used[-1]]])
    if real:
        old = json.load(open(os.path.join(ROOT, 'docs', 'cartera_combinada_resultado.json'), encoding='utf-8'))['mensual']
        mo = group(ds, r, lambda d: d[:7])
        for n, k in (('HLP', 'P57 vault HLP'), ('carry', 'P15 Binance')):
            ks = [m for m in mo if m in old[k] and m != '2025-03']
            info[f'corr_mensual_{n}'] = float(np.corrcoef([mo[m] for m in ks], [old[k][m] for m in ks])[0, 1])
    return ds, info, crit


def run(w, per, *a, **k):
    cf = CFG[w]
    return vault(per, cf['disc'], *a, **k) if w == 'p147' else etf(dict(cf, p=w), per, cf['disc'], *a, **k)


def selftest():
    rng, ok = np.random.default_rng(3), []
    rf = lambda _d: .04  # noqa: E731
    d0 = dt.date(2013, 12, 31)
    days = [d0 + dt.timedelta(days=i) for i in range((dt.date(2026, 12, 30) - d0).days + 1)]
    iso = [d.isoformat() for d in days]
    path = lambda x: dict(zip(iso, np.cumprod(1 + x)))  # noqa: E731
    n = len(iso)
    for prem in (0, 1):
        for w, y in (('p148', .006), ('p149', .004)):
            px = {CFG[w]['etf']: path(.04 / 365 + prem * y / 365 + rng.normal(0, 1e-5, n)), 'BIL': path(np.full(n, .0386 / 365)),
                  'SPY': path(rng.normal(.0003, .01, n))}
            _, i, c = run(w, CFG[w]['disc'], px, rf)
            print(w, 'premio', prem, f"neto {i['neto']:+.4%}", 'PASA' if all(c.values()) else 'NO PASA')
            ok.append(bool(all(c.values())) == bool(prem))
        lit = path(rng.normal(0, .05, n))
        L = {'llp': path(.05 / 365 + prem * .10 / 365 + rng.normal(0, 5e-4, n) * 1), 'lit_spot': lit, 'lit_perp': lit,
             'lit_funding': dict.fromkeys(iso, .10 / 365)}
        _, i, c = run('p147', CFG['p147']['disc'], L, rf)
        print('p147 premio', prem, f"por año {i['neto']:+.2%}", 'PASA' if all(c.values()) else 'NO PASA')
        ok.append(bool(all(c.values())) == bool(prem))
    # cuenta exacta de la versión armable: vault 15%, LIT fijo en 2, funding 10% por año
    L = {'llp': path(np.full(n, .15 / 365)), 'lit_spot': dict.fromkeys(iso, 2.0), 'lit_perp': dict.fromkeys(iso, 2.0),
         'lit_funding': dict.fromkeys(iso, .10 / 365)}
    _, i, _ = run('p147', CFG['p147']['res'], L, rf)
    want = (150 + 20) / 1400 - .05
    print('armable', f"{i['armable']:.4%} esperado {want:.4%}")
    ok += [abs(i['armable'] - want) < 1e-9, abs(accrue(rf, dt.date(2025, 1, 1), dt.date(2026, 1, 1)) - .04) < 1e-12]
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
    ms, info, crit = run(a.which, cf['res'] if a.reserved else cf['disc'])
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in cf['keep']}
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== {a.which.upper()} {tag}: {len(ms)} períodos ({ms[0]} -> {ms[-1]})')
    f = lambda v: f'{v:+.5f}' if isinstance(v, float) else str(v)  # noqa: E731
    for k, v in info.items():
        print(f'  {k}: ' + (' '.join(map(f, v)) if isinstance(v, list) else
                            ' '.join(f'{y} {x:+.4f}' for y, x in v.items()) if isinstance(v, dict) else f(v)))
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> {a.which.upper()} {tag}: {"PASA" if ok else "NO PASA"}')
    json.dump(dict(periodo=[ms[0], ms[-1]], **info, criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=cf['doc']),
              open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
