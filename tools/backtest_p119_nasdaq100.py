"""P119 — reconstitucion anual del Nasdaq-100 (criterio: docs/p119_nasdaq100_reconstitucion_criterio.md).

Read-only, sin MT5, sin la DB de AIdan. Altas desde el wikitext de Wikipedia
(.cache_p119/hist.wiki), precios de Yahoo (cache en .cache_p119/).

Uso:
    python tools/backtest_p119_nasdaq100.py --fetch     # baja precios faltantes
    python tools/backtest_p119_nasdaq100.py             # descubrimiento
    python tools/backtest_p119_nasdaq100.py --reserved  # reserva (se niega si no paso)
"""
import argparse
import datetime as dt
import json
import os
import random
import re
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, yahoo  # noqa: E402

D = os.path.join(ROOT, '.cache_p119')
COST, COST_PES = 0.0020, 0.0030
DESC = range(2007, 2017)
RES = range(2017, 2026)


def parse_adds():
    t = open(os.path.join(D, 'hist.wiki'), encoding='utf-8').read()
    i = t.index('id="changes"')
    tab = t[i:t.index('\n|}', i)]
    out = []
    for r in tab.split('\n|-'):
        cells = [x[1:] for x in r.strip().split('\n') if x.startswith('|') and not x.startswith('|-')]
        if len(cells) < 6:
            continue
        d, at, why = cells[0].strip(), cells[1].strip(), cells[5]
        if 'annual' not in why.lower() or not at:
            continue
        e = dt.datetime.strptime(re.sub(r'\s+', ' ', d), '%B %d, %Y').date()
        out.append((e, at.replace('.', '-')))
    return out


def load(tk):
    p = os.path.join(D, f'{tk}.json')
    return json.load(open(p)) if os.path.exists(p) else None


def window(px, eff):
    """(precio lunes post-anuncio, precio F3, precio F2, precio F3+5) para la fecha efectiva eff."""
    days = sorted(px)
    f3 = max((d for d in days if d < eff.isoformat()), default=None)
    if not f3:
        return None
    f2 = (dt.date.fromisoformat(f3) - dt.timedelta(days=7)).isoformat()
    after = [d for d in days if d > f2]
    before = [d for d in days if d <= f2]
    if not after or not before or before[-1] < (dt.date.fromisoformat(f2) - dt.timedelta(days=4)).isoformat():
        return None
    ent = after[0]
    if ent >= f3 or f3 < (eff - dt.timedelta(days=5)).isoformat():
        return None
    post = [d for d in days if d > f3]
    return px[ent], px[f3], px[before[-1]], (px[post[4]] if len(post) > 4 else None), ent, f3


def eff_next_year(eff):
    """Misma regla un ano despues: lunes posterior al 3er viernes de diciembre."""
    y = eff.year + 1
    d = dt.date(y, 12, 1)
    fr = [d + dt.timedelta(days=k) for k in range(31) if (d + dt.timedelta(days=k)).weekday() == 4]
    return fr[2] + dt.timedelta(days=3)


def boot_by_year(rows, key, n=5000, seed=7):
    years = sorted({r['y'] for r in rows})
    by = {y: [key(r) for r in rows if r['y'] == y] for y in years}
    rnd = random.Random(seed)
    ms = []
    for _ in range(n):
        s = []
        for _ in years:
            s += by[rnd.choice(years)]
        ms.append(sum(s) / len(s))
    ms.sort()
    return ms[int(.025 * n)], ms[int(.975 * n)]


def measure(years):
    q = load('QQQ')
    rows, miss, noctl = [], [], 0
    for eff, tk in parse_adds():
        if eff.year not in years:
            continue
        px = load(tk)
        w = window(px, eff) if px else None
        wq = window(q, eff)
        if not w or not wq:
            miss.append(f'{tk}@{eff.year}')
            continue
        r = w[1] / w[0] - 1 - (wq[1] / wq[0] - 1)
        ann = w[0] / w[2] - 1 - (wq[0] / wq[2] - 1)
        post = (w[3] / w[1] - 1 - (wq[3] / wq[1] - 1)) if w[3] and wq[3] else None
        ne = eff_next_year(eff)
        wc, wqc = (window(px, ne), window(q, ne))
        ctl = (wc[1] / wc[0] - 1 - (wqc[1] / wqc[0] - 1)) if wc and wqc else None
        noctl += ctl is None
        rows.append(dict(y=eff.year, tk=tk, ex=r, ann=ann, post=post, ctl=ctl, ent=w[4], f3=w[5]))
    return rows, miss, noctl


def report(rows, miss, noctl, label, mid):
    pct = lambda x: f'{x * 100:+.2f}%'  # noqa: E731
    n = len(rows)
    print(f'\n== {label}: n={n} con precio, {len(miss)} sin precio ({", ".join(miss) or "-"}), {noctl} sin control')
    if n < 25:
        print('  n<25 => SIN VEREDICTO')
        return None
    m = lambda xs: sum(xs) / len(xs)  # noqa: E731
    net = m([r['ex'] for r in rows]) - COST
    lo, hi = boot_by_year(rows, lambda r: r['ex'] - COST)
    h1 = [r for r in rows if r['y'] < mid]
    h2 = [r for r in rows if r['y'] >= mid]
    m1, m2 = m([r['ex'] for r in h1]) - COST, m([r['ex'] for r in h2]) - COST
    pes = net + COST - COST_PES
    wc = [r for r in rows if r['ctl'] is not None]
    gross, ctl = m([r['ex'] for r in wc]), m([r['ctl'] for r in wc])
    dlo, dhi = boot_by_year(wc, lambda r: r['ex'] - r['ctl'])
    wins = sum(r['ex'] > COST for r in rows)
    print(f'  exceso neto medio {pct(net)}  CI95 por ano [{pct(lo)}, {pct(hi)}]  ganadas {wins}/{n}')
    print(f'  mitades: <{mid} {pct(m1)} (n={len(h1)}) | >={mid} {pct(m2)} (n={len(h2)})  | pesimista {pct(pes)}')
    print(f'  control (misma accion, ano siguiente): bruto {pct(gross)} vs control {pct(ctl)} '
          f'dif CI95 [{pct(dlo)}, {pct(dhi)}] (n={len(wc)})')
    posts = [r['post'] for r in rows if r['post'] is not None]
    print(f'  descriptivo: salto del anuncio (no operable) {pct(m([r["ann"] for r in rows]))} · '
          f'semana post-inclusion {pct(m(posts))}')
    for y in sorted({r['y'] for r in rows}):
        ys = [r['ex'] - COST for r in rows if r['y'] == y]
        print(f'    {y}: n={len(ys)} neto {pct(m(ys))}')
    c = [net > 0, lo > 0, m1 > 0 and m2 > 0, pes > 0, gross > ctl and dlo > 0]
    print('  criterios 1-5:', ['OK' if x else 'NO' for x in c])
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--reserved', action='store_true')
    a = ap.parse_args()
    if a.fetch:
        tks = sorted({tk for _, tk in parse_adds()} | {'QQQ'})
        for tk in tks:
            if load(tk) is None:
                try:
                    yahoo(tk, D)
                except Exception as e:  # noqa: BLE001
                    print(tk, 'ERROR', e)
                time.sleep(0.4)
        return
    rows, miss, noctl = measure(DESC)
    c = report(rows, miss, noctl, 'DESCUBRIMIENTO 2007-2016', 2012)
    ok = c is not None and all(c)
    print('\nRESULTADO descubrimiento:', 'PASA' if ok else ('SIN VEREDICTO' if c is None else 'NO PASA'))
    json.dump({'desc': {'n': len(rows), 'miss': miss, 'criterios': c, 'pasa': ok}},
              open(os.path.join(ROOT, 'docs', 'p119_nasdaq100_resultado.json'), 'w'), indent=1)
    if a.reserved:
        if not ok:
            print('reserva: NO se mira (el descubrimiento no paso)')
            return
        rows, miss, noctl = measure(RES)
        c = report(rows, miss, noctl, 'RESERVA 2017-2025', 2021)
        print('RESULTADO reserva:', 'PASA' if c and c[0] and c[1] and c[4] else 'NO PASA')


if __name__ == '__main__':
    main()
