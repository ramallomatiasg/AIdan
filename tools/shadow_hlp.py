"""
shadow_hlp.py — P57b: depósito VIRTUAL de USD 1.000 en el vault HLP de Hyperliquid, valuado con su serie pública.

NO OPERA: un solo POST de LECTURA a `https://api.hyperliquid.xyz/info` (vaultDetails) + el CSV público de FRED DTB3.
Sin cuenta, sin claves, sin MT5, no toca la DB de AIdan: escribe solo en `%APPDATA%/AIdan/state/hlp_shadow.db`.
Criterio declarado ANTES de juntar: docs/p57b_shadow_hlp_criterio.md (0c9fe93).

    python tools/shadow_hlp.py              # foto + reporte (lo que corre la tarea aidan-shadow-hlp)
    python tools/shadow_hlp.py --report     # solo reporte
    python tools/shadow_hlp.py --db <tmp>   # prueba
"""
import argparse
import datetime as dt
import json
import os
import sqlite3
import urllib.request

VAULT = '0xdfc24b077bc1425ad1dea75bcb6f8158e10df303'
INFO_URL = 'https://api.hyperliquid.xyz/info'
FRED_URL = 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3'
START_MS = int(dt.datetime(2026, 12, 11, tzinfo=dt.timezone.utc).timestamp() * 1000)
DEPOSIT, WITHDRAW_FEE = 1000.0, 1.0
DAY_MS = 86400000
P50_CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.cache_p50', 'dtb3.json')
DB = os.path.join(os.environ.get('APPDATA', '.'), 'AIdan', 'state', 'hlp_shadow.db')

SCHEMA = """
CREATE TABLE IF NOT EXISTS seg (t0 INTEGER, t1 INTEGER, r REAL, av0 REAL, src TEXT, fetched_ms INTEGER,
                                PRIMARY KEY (t0, t1));
CREATE TABLE IF NOT EXISTS snap (fetched_ms INTEGER PRIMARY KEY, av REAL, apr REAL, allow_deposits INTEGER,
                                 n_followers INTEGER, error TEXT);
CREATE TABLE IF NOT EXISTS bill (d TEXT PRIMARY KEY, rate REAL);
"""


def connect(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn


def fetch_vault():
    body = json.dumps({'type': 'vaultDetails', 'vaultAddress': VAULT}).encode()
    req = urllib.request.Request(INFO_URL, data=body, headers={'Content-Type': 'application/json',
                                                               'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def segments(window):
    """Tramos de UNA respuesta: pares consecutivos (t0, t1, r, av0). Nunca mezcla respuestas distintas."""
    av = [(int(t), float(v)) for t, v in window['accountValueHistory']]
    pnl = [(int(t), float(v)) for t, v in window['pnlHistory']]
    if [t for t, _ in av] != [t for t, _ in pnl]:
        raise ValueError('accountValueHistory y pnlHistory no comparten timestamps')
    out = []
    for i in range(len(av) - 1):
        t0, v0 = av[i]
        t1 = av[i + 1][0]
        if v0 <= 0 or t1 <= t0:
            continue
        out.append((t0, t1, (pnl[i + 1][1] - pnl[i][1]) / v0, v0))
    return out


def chain(segs):
    """Encadena tramos sin solaparse: ordena por inicio y toma el siguiente que empieza en/después del fin."""
    out, end = [], None
    for s in sorted(segs, key=lambda x: (x[0], -x[1])):
        if end is None or s[0] >= end:
            out.append(s)
            end = s[1]
    return out


def fetch_bills(conn):
    try:
        with urllib.request.urlopen(urllib.request.Request(FRED_URL, headers={'User-Agent': 'Mozilla/5.0'}),
                                    timeout=90) as r:
            lines = r.read().decode().splitlines()[1:]
        rows = [(d, float(v)) for d, v in (ln.split(',') for ln in lines[-400:]) if v not in ('', '.')]
        conn.executemany('INSERT OR REPLACE INTO bill VALUES (?, ?)', rows)
    except Exception as e:  # la letra es contexto: sin ella el reporte usa la última guardada
        print(f'  aviso: FRED no respondió ({e}); uso la letra guardada')
        if conn.execute('SELECT COUNT(*) FROM bill').fetchone()[0] == 0 and os.path.exists(P50_CACHE):
            conn.executemany('INSERT OR REPLACE INTO bill VALUES (?, ?)', sorted(json.load(open(P50_CACHE)).items()))


def snapshot(conn, now_ms):
    try:
        d = fetch_vault()
    except Exception as e:
        conn.execute('INSERT OR REPLACE INTO snap VALUES (?, NULL, NULL, NULL, NULL, ?)', (now_ms, str(e)[:300]))
        conn.commit()
        print(f'  ERROR al leer el vault: {e}')
        return
    port = dict(d['portfolio'])
    first = conn.execute('SELECT COUNT(*) FROM seg').fetchone()[0] == 0
    wins = [('week', 'week')] + ([('month', 'backfill')] if first else [])
    n = 0
    for w, src in wins:
        for t0, t1, r, av0 in segments(port[w]):
            tag = 'backfill' if t0 < START_MS else src
            n += conn.execute('INSERT OR IGNORE INTO seg VALUES (?, ?, ?, ?, ?, ?)',
                              (t0, t1, r, av0, tag, now_ms)).rowcount
    av_now = float(port['week']['accountValueHistory'][-1][1])
    conn.execute('INSERT OR REPLACE INTO snap VALUES (?, ?, ?, ?, ?, NULL)',
                 (now_ms, av_now, float(d.get('apr') or 0), int(bool(d.get('allowDeposits'))),
                  len(d.get('followers') or [])))
    fetch_bills(conn)
    conn.commit()
    print(f'  foto: vault ${av_now / 1e6:.1f} M, APR informado {float(d.get("apr") or 0):.2%}, tramos nuevos {n}')


def stats(segs):
    """Libro de USD 1.000 sobre tramos encadenados: valor, caída máx, peor día, días positivos."""
    v, peak, dd = 1.0, 1.0, 0.0
    days = {}
    for t0, t1, r, _ in segs:
        v *= 1 + r
        peak = max(peak, v)
        dd = max(dd, 1 - v / peak)
        k = t0 // DAY_MS
        days[k] = days.get(k, 1.0) * (1 + r)
    dret = [x - 1 for x in days.values()]
    span_d = (segs[-1][1] - segs[0][0]) / DAY_MS if segs else 0
    return dict(growth=v - 1, span_d=span_d, ann=(v - 1) / span_d * 365 if span_d else 0.0, dd=dd,
                worst_day=min(dret) if dret else 0.0, pos_days=sum(x > 0 for x in dret) / len(dret) if dret else 0.0,
                n_days=len(dret))


def report(conn):
    rows = conn.execute('SELECT t0, t1, r, av0, src FROM seg ORDER BY t0').fetchall()
    fwd = chain([r[:4] for r in rows if r[4] != 'backfill'])
    bk = chain([r[:4] for r in rows if r[4] == 'backfill'])
    bills = conn.execute('SELECT d, rate FROM bill ORDER BY d').fetchall()
    snap = conn.execute('SELECT fetched_ms, av, apr, allow_deposits, error FROM snap ORDER BY fetched_ms DESC LIMIT 1'
                        ).fetchone()
    print('P57b — HLP en papel (criterio docs/p57b_shadow_hlp_criterio.md)')
    if snap:
        ts = dt.datetime.fromtimestamp(snap[0] / 1000, dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
        print(f'  última foto {ts}: ' + (f'ERROR {snap[4]}' if snap[4] else
              f'vault ${snap[1] / 1e6:.1f} M, APR informado por HL {snap[2]:.2%}, depósitos '
              f'{"abiertos" if snap[3] else "CERRADOS"}'))
    if bk:
        s = stats(bk)
        print(f'  historia (backfill, NO cuenta): {s["span_d"]:.0f} días, {s["ann"]:+.2%}/año, caída máx {s["dd"]:.2%},'
              f' peor día {s["worst_day"]:+.2%}, días positivos {s["pos_days"]:.0%}')
    if not fwd:
        print('  hacia adelante: todavía sin tramos (arranca el 11-dic-2026)')
        return
    s = stats(fwd)
    d0 = dt.datetime.fromtimestamp(fwd[0][0] / 1000, dt.timezone.utc).strftime('%Y-%m-%d')
    letra = [r for d, r in bills if d >= d0] or [bills[-1][1]] if bills else []
    bill = sum(letra) / len(letra) / 100 if letra else 0.0
    usd = DEPOSIT * (1 + s['growth']) - WITHDRAW_FEE
    print(f'  hacia adelante desde {d0}: {s["span_d"]:.1f} días, {s["n_days"]} días con datos')
    print(f'    USD 1.000 → USD {usd:,.2f} (neto del retiro)  |  la letra en el mismo lapso → USD '
          f'{DEPOSIT * (1 + bill * s["span_d"] / 365):,.2f}')
    print(f'    {s["ann"]:+.2%}/año vs letra {bill:.2%}  · caída máx {s["dd"]:.2%} · peor día {s["worst_day"]:+.2%} · '
          f'días positivos {s["pos_days"]:.0%}')
    if not letra:
        print('    !! sin letra guardada: el criterio 1 no se puede evaluar (da NO)')
    crit = {'1_premio>2pts': bool(letra) and s['ann'] - bill > 0.02, '2_caida<5%': s['dd'] < 0.05,
            '3_peor_dia>-2%': s['worst_day'] > -0.02, '4_dias_pos>=60%': s['pos_days'] >= 0.60}
    print('    ' + '  '.join(f"[{'OK' if v else 'NO'}] {k}" for k, v in crit.items()))
    if s['dd'] >= 0.10:
        print('  !! CORTE TEMPRANO: la caída superó 10% ⇒ cerrar el HLP (criterio)')
    elif s['span_d'] < 90:
        print(f'  lectura a los 90 días (~11-mar-2027); faltan {90 - s["span_d"]:.0f}. Hasta entonces, descriptivo.')
    else:
        print(f'  >>> P57b: {"PASA" if all(crit.values()) else "NO PASA"}')


def main():
    import sys
    if getattr(sys.stdout, "reconfigure", None):  # consola cp1252 de Windows
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--db', default=DB)
    a = ap.parse_args()
    conn = connect(a.db)
    if not a.report:
        snapshot(conn, int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000))
    report(conn)


if __name__ == '__main__':
    main()
