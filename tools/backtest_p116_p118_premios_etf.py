"""P116 (PFF−LQD cubierto), P117 (BKLN cubierto), P118 (USMV/SPLV apalancados a beta 1 contra SPY). Mensual, en exceso de la letra.

Criterios declarados antes de medir (46b682c): docs/p116_preferentes_pff_criterio.md, docs/p117_prestamos_bkln_criterio.md,
docs/p118_baja_volatilidad_criterio.md.
Read-only: sin MT5, no toca la DB. Datos: .cache_p116/ .cache_p117/ .cache_p118/ (Yahoo adjclose), .cache_p50/dtb3.json.

  python tools/backtest_p116_p118_premios_etf.py p116|p117|p118 [--reserved]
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

SEED = 20261210
CFG = {'p116': dict(tk=('PFF', 'LQD', 'SPY', 'IEF'), disc=('2007-04', '2016-12'), res=('2017-01', '2026-11'),
                    doc='docs/p116_preferentes_pff_criterio.md', out='p116_preferentes_resultado.json'),
       'p117': dict(tk=('BKLN', 'HYG', 'SPY', 'IEF'), disc=('2011-04', '2018-12'), res=('2019-01', '2026-11'),
                    doc='docs/p117_prestamos_bkln_criterio.md', out='p117_prestamos_resultado.json'),
       'p118': dict(tk=('USMV', 'SPLV', 'SPY'), disc=('2011-11', '2018-12'), res=('2019-01', '2026-11'),
                    doc='docs/p118_baja_volatilidad_criterio.md', out='p118_baja_volatilidad_resultado.json')}


def excess(which, tk):
    c = os.path.join(ROOT, f'.cache_{which}')
    px = {t: json.load(open(os.path.join(c, f'{t}.json'))) for t in tk}
    tb = step(os.path.join(ROOT, '.cache_p50', 'dtb3.json'), 0.01)
    cal = sorted(set.intersection(*(set(px[t]) for t in tk)))
    me = {}
    for k in cal:
        me[k[:7]] = k
    ms = sorted(me)[:-1] if sorted(me)[-1] >= '2026-12' else sorted(me)  # el mes en curso no está cerrado
    out = {}
    for a, b in zip(ms[:-1], ms[1:]):
        rf = tb(dt.date.fromisoformat(me[a])) / 12
        out[b] = {t: px[t][me[b]] / px[t][me[a]] - 1 - rf for t in tk}
    return out


def ols(y, xs):
    X = np.column_stack([np.ones(len(y))] + xs)
    return np.linalg.lstsq(X, y, rcond=None)[0]


def sh(x):
    return float(np.mean(x) / np.std(x, ddof=1) * np.sqrt(12))


def mdd(x):
    eq = np.cumprod(1 + np.asarray(x))
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def series(which, ex, dm, used):
    """Devuelve (neto, pesimista, info) de la estrategia sobre los meses `used`, con parámetros de `dm`."""
    g = lambda t, ms: np.array([ex[m][t] for m in ms])  # noqa: E731
    if which in ('p116', 'p117'):
        base = (lambda ms: g('PFF', ms) - g('LQD', ms)) if which == 'p116' else (lambda ms: g('BKLN', ms))
        b = ols(base(dm), [g('SPY', dm), g('IEF', dm)])
        h = base(used) - b[1] * g('SPY', used) - b[2] * g('IEF', used)
        return h - 0.0005, h - 0.0010, dict(beta_spy=float(b[1]), beta_ief=float(b[2]))
    legs, legp, info = [], [], {}
    for t in ('USMV', 'SPLV'):
        beta = ols(g(t, dm), [g('SPY', dm)])[1]
        lev = 1 / beta
        raw = g(t, used) * lev - g('SPY', used)
        legs.append(raw - 0.0005 - (lev - 1) * 0.01 / 12)
        legp.append(raw - 0.0010 - (lev - 1) * 0.02 / 12)
        info[f'beta_{t}'] = float(beta)
        info[f'pata_{t}_neto'] = float(legs[-1].mean())
    return (legs[0] + legs[1]) / 2, (legp[0] + legp[1]) / 2, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('which', choices=sorted(CFG))
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    cf = CFG[a.which]
    out = os.path.join(ROOT, 'docs', cf['out'])
    guard(a.reserved, out)
    ex = excess(a.which, cf['tk'])
    dm = [m for m in sorted(ex) if cf['disc'][0] <= m <= cf['disc'][1]]
    per = cf['res'] if a.reserved else cf['disc']
    used = [m for m in sorted(ex) if per[0] <= m <= per[1]]
    net, pes, info = series(a.which, ex, dm, used)
    n, h = len(used), len(used) // 2
    ci = bootci(net, np.random.default_rng(SEED))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    P = a.which.upper()
    print(f'== {P} {tag}: {n} meses ({used[0]} -> {used[-1]}); ' + '  '.join(f'{k} {v:+.3f}' for k, v in info.items()))
    print(f'  alfa neto {net.mean():+.3%}/mes  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {net[:h].mean():+.3%} / '
          f'{net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    desc = {f'sharpe_{t}': sh([ex[m][t] for m in used]) for t in cf['tk']}
    lead = cf['tk'][0]
    lx = [ex[m][lead] for m in used]
    desc.update({f'exceso_{lead}': float(np.mean(lx)), f'peor_mes_{lead}': float(min(lx)), f'caida_max_{lead}': mdd(lx),
                 'sharpe_estrategia': sh(net), 'caida_max_estrategia': mdd(net)})
    if a.which == 'p116':
        desc['pff_menos_lqd_sin_cubrir'] = float(np.mean([ex[m]['PFF'] - ex[m]['LQD'] for m in used]))
    if a.which == 'p117':
        desc['bkln_menos_hyg'] = float(np.mean([ex[m]['BKLN'] - ex[m]['HYG'] for m in used]))
        desc['peor_mes_usd500'] = 500 * desc['peor_mes_BKLN']
    print('  descriptivo: ' + '  '.join(f'{k} {v:+.3f}' for k, v in desc.items()))
    crit = {'1_alfa_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
            '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '12'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> {P} {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=[used[0], used[-1]], **info, alfa_neto=float(net.mean()), ci=list(ci),
                   mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()), **desc,
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=f"{cf['doc']} (46b682c)"),
              open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
