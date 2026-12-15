"""P130: carry del peso argentino en dólares — plazo fijo en pesos (BCRA 1189) contra el dólar CCL implícito (GGAL.BA x10 / GGAL).

Criterio declarado antes de medir (5eca9d7): docs/p130_carry_peso_ccl_criterio.md.
Read-only: sin MT5, no toca la DB. Datos: .cache_p130/ (fetch_p130_cache.py), .cache_p50/dtb3.json.

  python tools/backtest_p130_carry_peso.py [--reserved]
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
from backtest_p116_p118_premios_etf import mdd  # noqa: E402

SEED = 20261215
C = os.path.join(ROOT, '.cache_p130')
OUT = os.path.join(ROOT, 'docs', 'p130_carry_peso_resultado.json')
PER = {'disc': ('2003-02', '2014-12'), 'res': ('2015-01', '2026-11')}


def months():
    ba, us = json.load(open(os.path.join(C, 'GGAL.BA.json'))), json.load(open(os.path.join(C, 'GGAL.json')))
    rate = step(os.path.join(C, 'bcra_1189.json'))
    tb = step(os.path.join(ROOT, '.cache_p50', 'dtb3.json'), 0.01)
    me = {}
    for k in sorted(set(ba) & set(us)):
        me[k[:7]] = k
    keys = sorted(me)
    if keys[-1] >= '2026-12':
        keys = keys[:-1]
    rows = []
    for a, b in zip(keys[:-1], keys[1:]):
        da, db = dt.date.fromisoformat(me[a]), dt.date.fromisoformat(me[b])
        days = (db - da).days
        ccl_a, ccl_b = ba[me[a]] * 10 / us[me[a]], ba[me[b]] * 10 / us[me[b]]
        r = rate(da)
        usd = (1 + r / 100 * days / 365) * ccl_a / ccl_b - 1
        rf = tb(da) * days / 360
        rows.append(dict(m=b, ex=usd - rf, r=r, ccl=ccl_a))
    for i, x in enumerate(rows):        # filtro: tasa mensual > suba media del CCL de los 3 meses previos (datos hasta t)
        if i >= 3:
            dev = (rows[i]['ccl'] / rows[i - 3]['ccl']) ** (1 / 3) - 1
            x['on'] = x['r'] / 1200 > dev
        else:
            x['on'] = False
    return rows


def version(rows, which, cost, yearly):
    ex = np.array([x['ex'] for x in rows])
    if which == 'A':
        net = ex.copy()
        net[0] -= cost
        for i in range(12, len(net), 12):
            net[i] -= yearly
        return net
    on = np.array([x['on'] for x in rows])
    net = np.where(on, ex, 0.0)
    entries = on & ~np.concatenate([[False], on[:-1]])
    return net - entries * cost


def stats(net):
    h = len(net) // 2
    good, bad = net[net > 0], net[net < 0]
    return dict(media=float(net.mean()), mitades=[float(net[:h].mean()), float(net[h:].mean())],
                pct_meses_pos=float((net > 0).mean()),
                bueno_sobre_malo=float(good.mean() / -bad.mean()) if len(good) and len(bad) else None,
                peor_mes=float(net.min()), mejor_mes=float(net.max()), caida_max=mdd(net),
                peor_mes_usd500=500 * float(net.min()), anual=float(net.mean() * 12))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    guard(a.reserved, OUT)
    per = PER['res'] if a.reserved else PER['disc']
    rows = [x for x in months() if per[0] <= x['m'] <= per[1]]
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P130 {tag}: {len(rows)} meses ({rows[0]["m"]} -> {rows[-1]["m"]})')
    res, ok_any = {}, False
    for v in ('A', 'B'):
        net = version(rows, v, 0.005, 0.0)
        pes = version(rows, v, 0.01, 0.005 if v == 'A' else 0.0)
        ci = bootci(net, np.random.default_rng(SEED))
        st = stats(net)
        crit = {'1_media>0': st['media'] > 0, '2_CI_inf>0': ci[0] > 0,
                '3_dos_mitades>0': min(st['mitades']) > 0, '4_pesimista>0': pes.mean() > 0}
        if a.reserved:
            crit = {k: c for k, c in crit.items() if k[0] in '12'}
        ok = all(crit.values())
        ok_any |= ok
        extra = f'  meses en pesos {np.mean([x["on"] for x in rows]):.0%}' if v == 'B' else ''
        print(f'  Version {v}: exceso {st["media"]:+.3%}/mes ({st["anual"]:+.1%}/año) CI95 [{ci[0]:+.3%}, {ci[1]:+.3%}] '
              f'mitades {st["mitades"][0]:+.3%} / {st["mitades"][1]:+.3%}  pesimista {pes.mean():+.3%}{extra}')
        print(f'    meses positivos {st["pct_meses_pos"]:.0%}  mes bueno / mes malo {st["bueno_sobre_malo"]:.2f}  '
              f'peor mes {st["peor_mes"]:+.1%} (USD 500: {st["peor_mes_usd500"]:+.0f})  mejor {st["mejor_mes"]:+.1%}  '
              f'caida max {st["caida_max"]:+.1%}')
        for k, c in crit.items():
            print(f"      [{'OK ' if c else 'NO '}] {k}")
        res[v] = dict(**st, ci=list(ci), pesimista=float(pes.mean()), criterios={k: bool(c) for k, c in crit.items()},
                      PASA=bool(ok))
    print(f'  >>> P130 {tag}: {"PASA" if ok_any else "NO PASA"}')
    path = OUT.replace('.json', '_reserva.json') if a.reserved else OUT
    json.dump(dict(meses=len(rows), periodo=[rows[0]['m'], rows[-1]['m']], versiones=res, PASA=bool(ok_any),
                   criterio='docs/p130_carry_peso_ccl_criterio.md (5eca9d7)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
