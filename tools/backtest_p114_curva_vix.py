"""P114 — SVXY solo con la curva del VIX en contango (VIX3M/VIX > 1 al cierre anterior), si no la letra.

Criterio declarado antes de medir: docs/p114_curva_vix_svxy_criterio.md (990dfb6).
Read-only: sin MT5, no toca la DB. Datos: .cache_p114/ (Yahoo adjclose), .cache_p50/dtb3.json (FRED DTB3).

  python tools/backtest_p114_curva_vix.py              # oct-2011 -> dic-2018
  python tools/backtest_p114_curva_vix.py --reserved   # ene-2019 -> nov-2026, solo si pasó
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

C = os.path.join(ROOT, '.cache_p114')
COST, PESS, SEED, USD = 0.0005, 0.0010, 20261209, 500


def load(t):
    return json.load(open(os.path.join(C, f'{t}.json')))


def daily(cost):
    sv, vx, v3, spy = load('SVXY'), load('^VIX'), load('^VIX3M'), load('SPY')
    tb = step(os.path.join(ROOT, '.cache_p50', 'dtb3.json'), 0.01)
    cal = sorted(set(sv) & set(vx) & set(v3) & set(spy))
    rows, prev_in = [], False
    for i in range(1, len(cal)):
        a, b = cal[i - 1], cal[i]
        days = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
        rf = tb(dt.date.fromisoformat(a)) * days / 360
        inn = v3[a] / vx[a] > 1
        r_sv = sv[b] / sv[a] - 1
        r = (r_sv if inn else rf) - (cost if inn != prev_in else 0.0)
        prev_in = inn
        rows.append((b, r, r_sv, spy[b] / spy[a] - 1, rf, inn))
    return rows


def monthly(rows):
    m = {}
    for d, r, rs, rp, rf, _ in rows:
        x = m.setdefault(d[:7], [1, 1, 1, 1])
        x[0] *= 1 + r; x[1] *= 1 + rs; x[2] *= 1 + rp; x[3] *= 1 + rf
    return {k: [v[0] - v[3], v[1] - v[3], v[2] - v[3]] for k, v in m.items()}


def mdd(r):
    eq = np.cumprod(1 + np.asarray(r))
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'docs', 'p114_curva_vix_resultado.json')
    guard(a.reserved, out)
    per = ('2019-01', '2026-11') if a.reserved else ('2011-10', '2018-12')
    rd, rp = daily(COST), daily(PESS)
    rd = [x for x in rd if per[0] <= x[0][:7] <= per[1]]
    rp = [x for x in rp if per[0] <= x[0][:7] <= per[1]]
    md, mp = monthly(rd), monthly(rp)
    ms = sorted(md)
    net = np.array([md[k][0] for k in ms]); pes = np.array([mp[k][0] for k in ms])
    bh = np.array([md[k][1] for k in ms]); sp = np.array([md[k][2] for k in ms])
    n, h = len(ms), len(ms) // 2
    rng = np.random.default_rng(SEED)
    ci = bootci(net, rng)
    X = np.column_stack([np.ones(n), sp])
    beta = np.linalg.lstsq(X, net, rcond=None)[0]
    ci_a = bootci(net - X @ beta + beta[0], rng)
    worst_day = min(x[1] for x in rd)
    worst_bh = min(x[2] for x in rd)
    sh = lambda x: float(x.mean() / x.std(ddof=1) * np.sqrt(12))
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P114 {tag}: {n} meses ({ms[0]} -> {ms[-1]}), en SVXY {np.mean([x[5] for x in rd]):.0%} de los días')
    print(f'  exceso neto {net.mean():+.3%}/mes  CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}]  mitades {net[:h].mean():+.3%} / '
          f'{net[h:].mean():+.3%}  pesimista {pes.mean():+.3%}')
    print(f'  alfa sobre SPY {beta[0]:+.3%}/mes  CI95 [{ci_a[0]:+.3%}, {ci_a[1]:+.3%}]  beta {beta[1]:+.2f}')
    print(f'  peor día {worst_day:+.1%}  peor mes {net.min():+.1%}  caída máx {mdd(net):+.1%}  '
          f'(con USD {USD}: peor día {worst_day * USD:+.0f}, caída máx {mdd(net) * USD:+.0f})')
    print(f'  descriptivo: SVXY siempre {bh.mean():+.3%}/mes, peor día {worst_bh:+.1%}, caída máx {mdd(bh):+.1%}; '
          f'Sharpe filtro {sh(net):.2f}  SVXY {sh(bh):.2f}  SPY {sh(sp):.2f}')
    crit = {'1_media_neta>0': net.mean() > 0, '2_CI_inf>0': ci[0] > 0,
            '3_dos_mitades>0': net[:h].mean() > 0 and net[h:].mean() > 0, '4_pesimista>0': pes.mean() > 0,
            '5_alfa_SPY>0_CI>0': beta[0] > 0 and ci_a[0] > 0, '6_peor_dia>-50%': worst_day > -0.5}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '1256'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P114 {tag}: {"PASA" if ok else "NO PASA"}')
    path = out.replace('.json', '_reserva.json') if a.reserved else out
    json.dump(dict(meses=n, periodo=[ms[0], ms[-1]], neta=float(net.mean()), ci=list(ci),
                   mitades=[float(net[:h].mean()), float(net[h:].mean())], pesimista=float(pes.mean()),
                   alfa=float(beta[0]), ci_alfa=list(ci_a), beta_spy=float(beta[1]), peor_dia=float(worst_day),
                   peor_mes=float(net.min()), caida_max=float(mdd(net)), svxy_siempre=float(bh.mean()),
                   svxy_peor_dia=float(worst_bh), criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p114_curva_vix_svxy_criterio.md (990dfb6)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
