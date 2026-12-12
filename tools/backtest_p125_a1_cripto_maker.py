"""P125: A1 (reversión a 2σ, media y desvío de 20 cierres M15) en perpetuos BTC/ETH con órdenes límite (maker).

Criterio declarado antes de medir (fe4edf6): docs/p125_a1_cripto_maker_criterio.md.
Read-only: sin MT5, no toca la DB. Datos: .cache_p125/{BTCUSDT,ETHUSDT}.npz (velas M15 de Binance USDⓈ-M),
.cache_p15/{BTC,ETH}.json (funding de Binance cada 8 h).

  python tools/backtest_p125_a1_cripto_maker.py [--reserved]
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from screen_generators import roll_mean, roll_std  # noqa: E402  (misma banda que gen_A1)
from backtest_p93_ebp_sp500 import ROOT, guard  # noqa: E402

SEED = 20261211
H = 32
PER = {'disc': ('2021-01-01', '2024-01-01'), 'res': ('2024-01-01', '2026-12-01')}
COST = {'principal': dict(tick=1e-4, maker=1.5e-4, taker=4.5e-4), 'pesimista': dict(tick=2e-4, maker=2e-4, taker=5e-4)}
SYMS = {'BTCUSDT': 'BTC', 'ETHUSDT': 'ETH'}
OUT = os.path.join(ROOT, 'docs', 'p125_a1_cripto_maker_resultado.json')


def ms(d):
    return int(dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp() * 1000)


def load(sym):
    z = np.load(os.path.join(ROOT, '.cache_p125', f'{sym}.npz'))
    d = {k: z[k] for k in ('t', 'o', 'h', 'l', 'c')}
    d['ma'], d['sd'] = roll_mean(d['c'], 20), roll_std(d['c'], 20)
    f = np.array(json.load(open(os.path.join(ROOT, '.cache_p15', f'{SYMS[sym]}.json')))['funding'])
    d['ft'], d['fc'] = f[:, 0], np.concatenate([[0.0], np.cumsum(f[:, 1])])
    return d


def exits(d, K, D, cs):
    """Salida de entradas llenadas durante la vela K (dirección D=+1/−1): límite en la media de la vela anterior,
    llenado si el precio la cruza por más de un tick; si no, cierre de la vela K+H a mercado.
    Devuelve (índice de salida, precio, fue_maker)."""
    J = K[:, None] + np.arange(1, H + 1)[None, :]
    tg = d['ma'][J - 1]
    hit = np.where(D[:, None] > 0, d['h'][J] > tg * (1 + cs['tick']), d['l'][J] < tg * (1 - cs['tick']))
    anyh = hit.any(1)
    first = hit.argmax(1)
    e = np.where(anyh, K + 1 + first, K + H)
    px = np.where(anyh, tg[np.arange(len(K)), first], d['c'][K + H])
    return e, px, anyh


def pnl(d, K, D, entry, e, px, maker_exit, cs, entry_fee=None, force_taker=False):
    gross = D * (px / entry - 1)
    fee_in = cs['maker'] if entry_fee is None else entry_fee
    fee_out = np.where(maker_exit & (not force_taker), cs['maker'], cs['taker'])
    t_in, t_out = d['t'][K], d['t'][e] + 900_000
    fund = d['fc'][np.searchsorted(d['ft'], t_out, 'right')] - d['fc'][np.searchsorted(d['ft'], t_in, 'right')]
    return gross - fee_in - fee_out - D * fund


def principal(d, lo, hi, cs):
    """Recorre las velas con una posición a la vez. Devuelve índices de llenado, direcciones y precios de entrada."""
    K, D, P, amb = [], [], [], 0
    i = max(lo, 21)
    tk = cs['tick']
    while i < hi:
        m, s = d['ma'][i - 1], d['sd'][i - 1]
        if not np.isfinite(m) or s <= 0:
            i += 1
            continue
        bl, bh = m - 2 * s, m + 2 * s
        lg, sh = d['l'][i] < bl * (1 - tk), d['h'][i] > bh * (1 + tk)
        if lg and sh:
            amb += 1
            i += 1
            continue
        if not (lg or sh):
            i += 1
            continue
        k, di = i, (1 if lg else -1)
        e, _, _ = exits(d, np.array([k]), np.array([di]), cs)
        K.append(k)
        D.append(di)
        P.append(bl if lg else bh)
        i = int(e[0]) + 1
    return np.array(K), np.array(D), np.array(P), amb


def week_boot(x, wk, rng, reps=2000):
    u, inv = np.unique(wk, return_inverse=True)
    groups = [np.where(inv == g)[0] for g in range(len(u))]
    bs = []
    for _ in range(reps):
        pick = rng.integers(0, len(groups), len(groups))
        bs.append(np.concatenate([groups[g] for g in pick]))
    m = np.sort([x[b].mean() for b in bs])
    return float(m[int(.025 * reps)]), float(m[int(.975 * reps)])


def run(data, per, cs, force_taker=False):
    res = {}
    for sym, d in data.items():
        lo, hi = np.searchsorted(d['t'], ms(per[0])), np.searchsorted(d['t'], ms(per[1]))
        hi = min(hi, len(d['t']) - H - 1)
        K, D, P, amb = principal(d, lo, hi, cs)
        e, px, mk = exits(d, K, D, cs)
        r = pnl(d, K, D, P, e, px, mk, cs, force_taker=force_taker)
        res[sym] = dict(K=K, D=D, r=r, mk=mk, amb=amb, lo=lo, hi=hi, e=e)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    guard(a.reserved, OUT)
    per = PER['res'] if a.reserved else PER['disc']
    data = {s: load(s) for s in SYMS}
    cs = COST['principal']
    R = run(data, per, cs)
    rng = np.random.default_rng(SEED)
    allr = np.concatenate([R[s]['r'] for s in SYMS])
    tt = np.concatenate([data[s]['t'][R[s]['K']] for s in SYMS])
    order = np.argsort(tt)
    allr, tt = allr[order], tt[order]
    wk = (tt // (7 * 86_400_000)).astype(np.int64)
    n, h = len(allr), len(allr) // 2
    ci = week_boot(allr, wk, rng)
    by = {s: float(R[s]['r'].mean()) for s in SYMS}
    pes = run(data, per, COST['pesimista'])
    pes_m = float(np.concatenate([pes[s]['r'] for s in SYMS]).mean())
    tak = run(data, per, cs, force_taker=True)
    tak_m = float(np.concatenate([tak[s]['r'] for s in SYMS]).mean())
    # control: mismo número de entradas por instrumento, velas y dirección al azar, entrada maker a la apertura
    ctrl = []
    for _ in range(200):
        rr = []
        for s, d in data.items():
            nn = len(R[s]['K'])
            K = rng.integers(R[s]['lo'] + 21, R[s]['hi'], nn)
            D = rng.choice([-1, 1], nn)
            e, px, mk = exits(d, K, D, cs)
            rr.append(pnl(d, K, D, d['o'][K], e, px, mk, cs))
        ctrl.append(np.concatenate(rr).mean())
    p95 = float(np.percentile(ctrl, 95))
    days = (ms(per[1]) - ms(per[0])) / 86_400_000
    mk_all = np.concatenate([R[s]['mk'] for s in SYMS])
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P125 {tag} {per[0]} -> {per[1]}: n={n} ({", ".join(f"{s} {len(R[s][chr(114)])}" for s in SYMS)}), '
          f'ambiguas {sum(R[s]["amb"] for s in SYMS)}')
    print(f'  neto {allr.mean():+.4%}/trade  CI95 sem [{ci[0]:+.4%}, {ci[1]:+.4%}]  mitades {allr[:h].mean():+.4%} / '
          f'{allr[h:].mean():+.4%}')
    print('  por instrumento: ' + '  '.join(f'{s} {v:+.4%}' for s, v in by.items()))
    print(f'  control azar media {np.mean(ctrl):+.4%} p95 {p95:+.4%}   pesimista {pes_m:+.4%}   salida siempre taker {tak_m:+.4%}')
    # descriptivo en USD con 500 por instrumento a 1x (sin interés compuesto)
    daily = {}
    for s in SYMS:
        for k, r in zip(R[s]['K'], R[s]['r']):
            day = int(data[s]['t'][k] // 86_400_000)
            daily[day] = daily.get(day, 0.0) + 500 * r
    desc = dict(trades_por_dia=n / days, pct_salida_media=float(mk_all.mean()), peor_trade=float(allr.min()),
                mejor_trade=float(allr.max()), usd_por_anio_500x2=float(500 * allr.sum() / (days / 365.25)),
                peor_dia_usd=float(min(daily.values())), salida_siempre_taker=tak_m)
    print('  descriptivo: ' + '  '.join(f'{k} {v:+.4f}' for k, v in desc.items()))
    crit = {'1_media>0_n>=200': allr.mean() > 0 and n >= 200, '2_CI_inf>0': ci[0] > 0,
            '3_dos_mitades>0': allr[:h].mean() > 0 and allr[h:].mean() > 0,
            '4_BTC_y_ETH>0': all(v > 0 for v in by.values()), '5_>p95_azar': allr.mean() > p95, '6_pesimista>0': pes_m > 0}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '124'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P125 {tag}: {"PASA" if ok else "NO PASA"}')
    path = OUT.replace('.json', '_reserva.json') if a.reserved else OUT
    json.dump(dict(n=n, periodo=list(per), neto=float(allr.mean()), ci=list(ci),
                   mitades=[float(allr[:h].mean()), float(allr[h:].mean())], por_instrumento=by,
                   control_media=float(np.mean(ctrl)), control_p95=p95, pesimista=pes_m, **desc,
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p125_a1_cripto_maker_criterio.md (fe4edf6)'), open(path, 'w'), indent=1)
    print(f'-> {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
