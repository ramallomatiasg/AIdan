"""Cómo quedaría la cartera de AIdan 2 sumando P129 (prestar USDT en Bitfinex). Descriptivo, read-only.

Retornos mensuales alineados: docs/cartera_combinada_resultado.json (HLP, Bitfinex USD, carry Binance) y .cache_p129/.
Sin el costo de 1%/año de entrada y salida en ninguna pieza (igual que cartera_combinada). La plata sin asignar cobra la letra.
  python tools/cartera_aidan2_con_usdt.py
"""
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from backtest_p129_prestamo_usdt import candles, series, tbill  # noqa: E402
from backtest_p93_ebp_sp500 import ROOT  # noqa: E402


def main():
    old = json.load(open(os.path.join(ROOT, 'docs', 'cartera_combinada_resultado.json'), encoding='utf-8'))['mensual']
    b = {'HLP': old['P57 vault HLP'], 'USD': old['P80 préstamo Bitfinex'], 'Carry': old['P15 Binance']}
    ks = sorted(b['HLP'])
    lo = dt.date.fromisoformat(ks[0] + '-01')
    hi = dt.date.fromisoformat(ks[-1] + '-28') + dt.timedelta(days=4)
    hi -= dt.timedelta(days=hi.day)
    days = [lo + dt.timedelta(days=i) for i in range((hi - lo).days + 1)]
    tb = tbill()
    y, _ = series(candles('fust_a30_p2_p30'), candles('ustusd'), days, 1.0, .15, True, tb)
    yu, _ = series(candles('fusd_a30_p2_p30'), None, days, 1.0, .15, True, tb)
    ust, usd, bill = ({k: 0.0 for k in ks} for _ in range(3))
    for d, v, u in zip(days, y, yu):
        k = d.isoformat()[:7]
        ust[k] += v
        usd[k] += u
        bill[k] += tb(d) / 365
    print(f'{ks[0]} -> {ks[-1]} ({len(ks)} meses) · control: USD recalculado contra el guardado, dif máx '
          f'{max(abs(usd[k] - b["USD"][k]) for k in ks):.3%}')
    b['USDT'] = ust
    M = np.array([[b[s][k] for s in b] for k in ks])
    print('correlación mensual de USDT con: ' + ' · '.join(f'{s} {np.corrcoef(M[:, i], M[:, 3])[0, 1]:+.2f}' for i, s in enumerate(list(b)[:3])))

    def fixed(w):
        return np.array([sum(w[s] * b[s][k] for s in w) for k in ks])

    def learn(names, cap):
        out = []
        for i, k in enumerate(ks):
            prev = ks[max(0, i - 3):i]
            inn = [s for s in names if len(prev) == 3 and np.mean([b[s][p] - bill[p] for p in prev]) > 0]
            out.append(sum(cap[s] * b[s][k] for s in inn) + (1 - sum(cap[s] for s in inn)) * bill[k])
        return np.array(out)
    t = 1 / 3
    three = {'HLP': t, 'USD': t, 'Carry': t}
    four = dict.fromkeys(b, .25)
    split = {'HLP': t, 'USD': t / 2, 'USDT': t / 2, 'Carry': t}
    recent = np.array([k >= '2025' for k in ks])
    res = {}
    for name, x in (('fija, 3 piezas (hoy)', fixed(three)), ('fija, 4 piezas a 1/4', fixed(four)),
                    ('fija, tercio Bitfinex mitad USD mitad USDT', fixed(split)),
                    ('aprende, 3 piezas (hoy)', learn(three, three)), ('aprende, 4 piezas a 1/4', learn(four, four)),
                    ('aprende, tercio Bitfinex mitad y mitad', learn(split, split))):
        eq = np.cumprod(1 + x)
        dd = float((eq / np.maximum.accumulate(np.r_[1, eq])[1:] - 1).min())
        a = [float((1 + z).prod() ** (12 / len(z)) - 1) for z in (x, x[recent], x[-6:])]
        res[name] = dict(todo=a[0], desde_2025=a[1], ultimos6=a[2], peor_mes=float(x.min()), caida=dd)
        print(f'  {name:<44} todo {a[0]:+.2%}  2025-26 {a[1]:+.2%}  últ. 6 meses {a[2]:+.2%}  peor mes {x.min():+.2%}  caída {dd:.2%}')
    f = np.array([bill[k] for k in ks])
    print(f'  letra: todo {f.mean() * 12:.2%}  2025-26 {f[recent].mean() * 12:.2%}')
    json.dump(res, open(os.path.join(ROOT, 'docs', 'cartera_aidan2_con_usdt_resultado.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
