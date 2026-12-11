"""Tests de P57b (shadow_hlp.py): frontera (solo lectura) y cálculo. No tocan la red ni la DB de AIdan.

    python -m pytest tools/test_shadow_hlp_p57b.py -q
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import shadow_hlp as s  # noqa: E402

SRC = open(os.path.join(os.path.dirname(__file__), 'shadow_hlp.py'), encoding='utf-8').read()


def test_frontera_solo_lectura():
    # el único POST es a /info con vaultDetails; nada de exchange, firmas, claves ni MT5
    assert set(re.findall(r'https://[^\'"\s)`]+', SRC)) == {s.INFO_URL, s.FRED_URL}
    assert "'type': 'vaultDetails'" in SRC
    for bad in ('/exchange', 'signature', 'private_key', 'MetaTrader5', 'financial_news.db', 'vaultTransfer'):
        assert bad not in SRC, bad


def test_segments_usa_pnl_de_una_respuesta():
    w = {'accountValueHistory': [[0, '100'], [10, '110'], [20, '99']],
         'pnlHistory': [[0, '0'], [10, '1'], [20, '-0.5']]}
    seg = s.segments(w)
    assert [(a, b) for a, b, _, _ in seg] == [(0, 10), (10, 20)]
    assert abs(seg[0][2] - 0.01) < 1e-12                 # +1 sobre 100 (el salto de 100→110 es depósito, no ganancia)
    assert abs(seg[1][2] - (-1.5 / 110)) < 1e-12


def test_chain_no_solapa():
    segs = [(0, 10, .01, 1), (5, 15, .5, 1), (10, 20, .02, 1), (20, 30, -.01, 1)]
    assert [x[:2] for x in s.chain(segs)] == [(0, 10), (10, 20), (20, 30)]


def test_stats_caida_y_peor_dia():
    d = s.DAY_MS
    segs = [(0, d // 2, .01, 1), (d // 2, d, -.03, 1), (d, 2 * d, .005, 1)]
    st = s.stats(segs)
    assert abs(st['dd'] - .03) < 1e-12
    assert abs(st['worst_day'] - (1.01 * .97 - 1)) < 1e-12
    assert st['n_days'] == 2 and st['pos_days'] == .5


def test_db_propia(tmp_path):
    conn = s.connect(str(tmp_path / 'x.db'))
    assert {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")} >= {'seg', 'snap', 'bill'}
    assert 'hlp_shadow.db' in s.DB
