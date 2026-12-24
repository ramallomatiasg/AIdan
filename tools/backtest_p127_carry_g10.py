"""P127 — carry de monedas G10: largo las 3 de tasa más alta, corto las 3 más bajas, mensual.

Criterio declarado antes de medir: docs/p127_carry_g10_criterio.md (7e6728a).
Read-only: sin MT5, no toca la DB. Datos públicos de FRED (cache .cache_p22/ vía tools/hyp_data.py).

  python tools/backtest_p127_carry_g10.py --selftest   # control positivo + causalidad
  python tools/backtest_p127_carry_g10.py              # descubrimiento 1999-2012
  python tools/backtest_p127_carry_g10.py --reserved   # reserva 2013-26, solo si pasó
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hyp_data as h  # noqa: E402

FX = dict(h.FX, SEK=('DEXSDUS', True), NOK=('DEXNOUS', True))
RATES = dict(h.RATES, SEK='IR3TIB01SEM156N', NOK='IR3TIB01NOM156N')
CC = list(FX)
K, COST, SWAP, SWAP_PES = 3, 0.0005, 0.01, 0.02
BLK, BOOT, NRAND, SEED = 6, 5000, 1000, 20261223
OUT = os.path.join(h.ROOT, 'docs', 'p127_carry_g10_resultado.json')


def load():
    px = pd.DataFrame({c: h.fred(FX[c][0]).resample('ME').last() for c in CC})
    for c in CC:
        if FX[c][1]:
            px[c] = 1 / px[c]
    rt = pd.DataFrame({c: h.fred(RATES[c]) for c in CC + ['USD']})
    rt.index = rt.index + pd.offsets.MonthEnd(0)
    rt = rt.reindex(px.index).ffill()
    return px, rt


def weights(score):
    """score: filas = fin de mes, NaN = no participa. Devuelve pesos +1/3, -1/3."""
    w = pd.DataFrame(0.0, index=score.index, columns=score.columns)
    for t, row in score.iterrows():
        v = row.dropna().sort_values(kind='stable')
        if len(v) >= 2 * K:
            w.loc[t, v.index[:K]] = -1 / K
            w.loc[t, v.index[-K:]] = 1 / K
    return w


def rets(w, spot, carry, swap):
    """w decidido a fin de m, retorno en m+1 (ya alineado en spot/carry)."""
    turn = np.abs(np.diff(np.vstack([np.zeros(w.shape[1]), w]), axis=0)).sum(1)
    p = np.nansum(w * spot, axis=1)
    c = np.nansum(w * carry, axis=1)
    return p, c, p + c - COST * turn - swap / 12 * np.abs(w).sum(1)


def ci(x, rng):
    n, nb = len(x), int(np.ceil(len(x) / BLK))
    st = rng.integers(0, n - BLK + 1, (BOOT, nb))
    m = x[(st[:, :, None] + np.arange(BLK)).reshape(BOOT, -1)[:, :n]].mean(1)
    return [float(q) for q in np.percentile(m, [2.5, 97.5])]


def panel(px, rt):
    sig = rt.shift(1)                                    # tasa de m-1, conocida a fin de m
    spot = (px.shift(-1) / px - 1)                       # retorno de m+1
    carry = sig[CC].sub(sig['USD'], axis=0) / 1200
    score = sig[CC].where(px.notna() & carry.notna())
    return score, spot, carry


def permute(w, avail, perm):
    """bijección fija de nombres; si el destino no participa ese mes, sigue la permutación hasta uno que sí."""
    out = np.zeros_like(w)
    for i in range(len(w)):
        for j in np.nonzero(w[i])[0]:
            q = perm[j]
            while not avail[i, q]:
                q = perm[q]
            out[i, q] = w[i, j]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--reserved', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    px, rt = load()
    score, spot, carry = panel(px, rt)
    if a.selftest:
        s = spot.loc['1999-01':'2012-11']
        _, _, net = rets(weights(s).values, s.values, carry.loc[s.index].values, SWAP)
        assert net.mean() > 0.01, net.mean()
        rt2 = rt.copy(); rt2.loc['2008-01-01':] *= -3
        s2 = panel(px, rt2)[0]
        assert score.loc[:'2008-01-31'].equals(s2.loc[:'2008-01-31']), 'mira el futuro'
        return print(f'selftest OK: control positivo {net.mean():+.2%}/mes, señal causal')
    if a.reserved and not (os.path.exists(OUT) and json.load(open(OUT)).get('PASA')):
        sys.exit('El descubrimiento NO pasó (o no se corrió): la reserva no se mira.')
    # fila m = retorno de m+1 -> el período se define por el mes del retorno
    lo, hi = ('2012-12-31', '2026-10-31') if a.reserved else ('1998-12-31', '2012-11-30')
    sc = score.loc[lo:hi]
    S, C = spot.loc[sc.index].values, carry.loc[sc.index].values
    W = weights(sc).values
    p, c, net = rets(W, S, C, SWAP)
    pes = rets(W, S, C, SWAP_PES)[2]
    rng = np.random.default_rng(SEED)
    lohi = ci(net, rng)
    n, m = len(net), len(net) // 2
    eq = np.cumprod(1 + net); dd = float(np.max(1 - eq / np.maximum.accumulate(np.r_[1, eq])[1:]))
    avail = sc.notna().values
    rnd = [rets(permute(W, avail, rng.permutation(len(CC))), S, C, SWAP)[2].mean() for _ in range(NRAND)]
    p95 = float(np.percentile(rnd, 95))
    noj = sc.copy(); noj['JPY'] = np.nan
    nj = rets(weights(noj).values, S, C, SWAP)[2].mean()
    tag = 'RESERVA' if a.reserved else 'DESCUBRIMIENTO'
    print(f'== P127 {tag}: {n} meses (retornos {(sc.index[0] + pd.offsets.MonthEnd(1)).date()} -> '
          f'{(sc.index[-1] + pd.offsets.MonthEnd(1)).date()}), monedas por mes {avail.sum(1).min()}-{avail.sum(1).max()}')
    print(f'  neto {net.mean():+.3%}/mes ({net.mean() * 12:+.2%}/año)  CI95 [{lohi[0]:+.3%}, {lohi[1]:+.3%}]  mitades '
          f'{net[:m].mean():+.3%} / {net[m:].mean():+.3%}  pesimista {pes.mean():+.3%}  caída máx {dd:.1%}  '
          f'peor mes {net.min():+.1%}')
    print(f'  precio {p.mean():+.3%}  tasas {c.mean():+.3%}  bruto {(p + c).mean():+.3%}  | azar media {np.mean(rnd):+.3%} '
          f'p95 {p95:+.3%}  | sin JPY {nj:+.3%}')
    crit = {'1_media>0': net.mean() > 0, '2_CI_inf>0': lohi[0] > 0,
            '3_dos_mitades>0': net[:m].mean() > 0 and net[m:].mean() > 0, '4_pesimista>0': pes.mean() > 0,
            '5_media>p95_azar': net.mean() > p95, '6_caida<25%': dd < .25}
    if a.reserved:
        crit = {k: v for k, v in crit.items() if k[0] in '125'}
    for k, v in crit.items():
        print(f"    [{'OK ' if v else 'NO '}] {k}")
    ok = bool(all(crit.values()))
    print(f'  >>> P127 {tag}: {"PASA" if ok else "NO PASA"}')
    path = OUT.replace('.json', '_reserva.json') if a.reserved else OUT
    json.dump(dict(meses=n, neto=float(net.mean()), ci=lohi, mitades=[float(net[:m].mean()), float(net[m:].mean())],
                   pesimista=float(pes.mean()), precio=float(p.mean()), tasas=float(c.mean()), p95_azar=p95,
                   azar_media=float(np.mean(rnd)), sin_jpy=float(nj), caida_max=dd, peor_mes=float(net.min()),
                   criterios={k: bool(v) for k, v in crit.items()}, PASA=ok,
                   criterio='docs/p127_carry_g10_criterio.md (7e6728a)'), open(path, 'w'), indent=1)


if __name__ == '__main__':
    main()
