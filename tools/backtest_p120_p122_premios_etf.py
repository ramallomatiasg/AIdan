"""P120 (BIZD cubierto con SPY+HYG) y P122 (MBB cubierto con SPY+IEF). Mensual, en exceso de la letra.

Criterios declarados antes de medir (84170bd): docs/p120_credito_privado_bizd_criterio.md,
docs/p122_mbs_agencias_mbb_criterio.md. Read-only: sin MT5, no toca la DB. Datos: .cache_p120/ .cache_p122/, .cache_p50/dtb3.json.

  python tools/backtest_p120_p122_premios_etf.py p120|p122 [--reserved]
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402
from backtest_p108_angeles_caidos import bootci  # noqa: E402
from backtest_p116_p118_premios_etf import excess, ols, sh, mdd  # noqa: E402

SEED = 20261211
CFG = {'p120': dict(tk=('BIZD', 'SPY', 'HYG'), disc=('2013-03', '2019-12'), res=('2020-01', '2026-11'),
                    doc='docs/p120_credito_privado_bizd_criterio.md', out='p120_credito_privado_resultado.json'),
       'p122': dict(tk=('MBB', 'SPY', 'IEF'), disc=('2007-04', '2016-12'), res=('2017-01', '2026-11'),
                    doc='docs/p122_mbs_agencias_mbb_criterio.md', out='p122_mbs_agencias_resultado.json')}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('which', choices=sorted(CFG))
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    cf = CFG[a.which]
    out = os.path.join(ROOT, 'docs', cf['out'])
    guard(a.reserved, out)
    ex = excess(a.which, cf['tk'])
    lead, h1, h2 = cf['tk']
    dm = [m for m in sorted(ex) if cf['disc'][0] <= m <= cf['disc'][1]]
    per = cf['res'] if a.reserved else cf['disc']
    used = [m for m in sorted(ex) if per[0] <= m <= per[1]]
    g = lambda t, ms: np.array([ex[m][t] for m in ms])  # noqa: E731
    b = ols(g(lead, dm), [g(h1, dm), g(h2, dm)])
    hedged = g(lead, used) - b[1] * g(h1, used) - b[2] * g(h2, used)
    net, pes = hedged - 0.0005, hedged - 0.0010
    info = {f'beta_{h1}': float(b[1]), f'beta_{h2}': float(b[2])}
    n, h = len(used), len(used) // 2
    ci = bootci(net, np.random.default_rng(SEED))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    P = a.which.upper()
    print(f'== {P} {tag}: {n} meses ({used[0]} -> {used[-1]}); ' + '  '.join(f'{k} {v:+.3f}' for k, v in info.items()))
    print(f'  alfa neto {net.mean():+.3%}/mes  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {net[:h].mean():+.3%} / '
          f'{net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    lx = g(lead, used)
    desc = {f'sharpe_{t}': sh(g(t, used)) for t in cf['tk']}
    desc.update({f'exceso_{lead}': float(lx.mean()), f'peor_mes_{lead}': float(lx.min()), f'caida_max_{lead}': mdd(lx),
                 'sharpe_estrategia': sh(net), 'caida_max_estrategia': mdd(net), 'peor_mes_usd500': 500 * float(lx.min())})
    if a.which == 'p122':
        desc['mbb_menos_ief'] = float((g('MBB', used) - g('IEF', used)).mean())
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
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok, criterio=f"{cf['doc']} (84170bd)"),
              open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
