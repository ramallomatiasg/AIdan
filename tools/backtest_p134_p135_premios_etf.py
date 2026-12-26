"""P134 (EMB cubierto con SPY+IEF+HYG) y P135 (USCI cubierto con DBC). Mensual, en exceso de la letra.

Criterios declarados antes de medir: docs/p134_deuda_emergente_criterio.md (e0b7191),
docs/p135_curva_materias_primas_criterio.md (8715c6e).
Read-only: sin MT5, no toca la DB. Datos: .cache_p134/ .cache_p135/, .cache_p50/dtb3.json.

  python tools/backtest_p134_p135_premios_etf.py p134|p135 [--reserved]
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p108_angeles_caidos import bootci  # noqa: E402
from backtest_p116_p118_premios_etf import excess, mdd, ols, sh  # noqa: E402

SEED = 20261225
CFG = {'p134': dict(tk=('EMB', 'SPY', 'IEF', 'HYG'), disc=('2008-01', '2016-12'), res=('2017-01', '2026-11'),
                    doc='docs/p134_deuda_emergente_criterio.md (e0b7191)', out='p134_deuda_emergente_resultado.json'),
       'p135': dict(tk=('USCI', 'DBC'), disc=('2010-09', '2017-12'), res=('2018-01', '2026-11'),
                    doc='docs/p135_curva_materias_primas_criterio.md (8715c6e)', out='p135_curva_materias_primas_resultado.json')}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('which', choices=sorted(CFG))
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    cf = CFG[a.which]
    out = os.path.join(ROOT, 'docs', cf['out'])
    guard(a.reserved, out)
    ex = excess(a.which, cf['tk'])
    lead, hedges = cf['tk'][0], cf['tk'][1:]
    dm = [m for m in sorted(ex) if cf['disc'][0] <= m <= cf['disc'][1]]
    per = cf['res'] if a.reserved else cf['disc']
    used = [m for m in sorted(ex) if per[0] <= m <= per[1]]
    g = lambda t, ms: np.array([ex[m][t] for m in ms])  # noqa: E731
    b = ols(g(lead, dm), [g(t, dm) for t in hedges])[1:]
    hedged = g(lead, used) - sum(k * g(t, used) for k, t in zip(b, hedges))
    net, pes = hedged - 0.0005, hedged - 0.0010
    n, h = len(used), len(used) // 2
    ci = bootci(net, np.random.default_rng(SEED))
    tag, P = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO', a.which.upper()
    print(f'== {P} {tag}: {n} meses ({used[0]} -> {used[-1]})  betas ' + '  '.join(f'{t} {k:+.3f}' for t, k in zip(hedges, b)))
    print(f'  alfa neto {net.mean():+.3%}/mes  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {net[:h].mean():+.3%} / '
          f'{net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    lx = g(lead, used)
    desc = {f'sharpe_{t}': sh(g(t, used)) for t in cf['tk']}
    desc.update({f'exceso_{lead}': float(lx.mean()), f'{lead}_menos_{hedges[0]}': float((lx - g(hedges[0], used)).mean()),
                 'peor_mes': float(lx.min()), 'caida_max': mdd(lx), 'sharpe_estrategia': sh(net),
                 'caida_max_estrategia': mdd(net)})
    print('  descriptivo: ' + '  '.join(f'{k} {v:+.4f}' for k, v in desc.items()))
    crit = {'1_alfa_neto>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
            '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '12'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> {P} {tag}: {"PASA" if ok else "NO PASA"}')
    json.dump(dict(meses=n, periodo=[used[0], used[-1]], betas=dict(zip(hedges, map(float, b))), alfa_neto=float(net.mean()),
                   ci=list(ci), mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()), **desc,
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=cf['doc']),
              open(out.replace('.json', '_reserva.json') if a.reserved else out, 'w'), indent=1)


if __name__ == '__main__':
    main()
