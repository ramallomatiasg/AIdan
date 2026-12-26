"""Baja el cache de P134 (EMB, SPY, IEF, HYG), P135 (USCI, DBC) y P136 (fondos cerrados: precio y valor de cartera).
Read-only respecto de AIdan: sin MT5, no toca la DB. Solo imprime cobertura, ningún retorno.
  python tools/fetch_p134_p136_cache.py p134|p135|p136
"""
import json
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(__file__))
from fetch_p102_p104_cache import ROOT, UA, yahoo  # noqa: E402

TK = {'p134': ('EMB', 'SPY', 'IEF', 'HYG'), 'p135': ('USCI', 'DBC', 'SPY')}
# Lista fija, armada antes de bajar nada: fondos cerrados de EE.UU. grandes y viejos, por tipo.
CEF = {
    'municipales': 'NEA NAD NVG NZF NUV NAC NAN NRK MUB_ MYD MQY MQT MUC MUJ MHD MVF MYI MYN MUA BLE BTA BFK EIM VKQ VMO VGM VCV IIM '
                   'PMF PML PMX PCQ PNI PCK NMZ NKX DSM LEO DMF KTF'.replace('MUB_ ', ''),
    'bonos': 'PTY PCN PHK PFN PFL RCS PCM PKO PDI AWF HYT HIX HIO EAD ERC MMT MIN MCR CIF MGF DSU VVR PPR EVV EFT EFR JQC JFR FRA BGT '
             'BHK BKT WIW WIA ACP PCF EHI ESD EDD TEI GIM FAX MSD EMD NCV NCZ AVK CHI CHY LDP PSF RNP',
    'acciones': 'ADX GAM TY USA GDV GAB CET SOR ASG RVT BDJ BOE BGR BME ETV ETW ETY ETG EVT EXG EOI EOS HTD DNP UTF UTG RQI RFI NRO JRS '
                'IGR GUT HQH HQL THQ BST TDF CHN IIF KF TWN MXF GF EEA JOF JEQ',
}


def cef(d):
    ok = {}
    for kind, names in CEF.items():
        for t in names.split():
            rec = {}
            for k, sym in (('px', t), ('nav', f'X{t}X')):
                try:
                    r = requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}', headers=UA, timeout=60,
                                     params={'period1': 0, 'period2': int(time.time()), 'interval': '1d', 'events': 'split'})
                    res = r.json()['chart']['result'][0]
                    q = res['indicators']
                    cl = q['quote'][0]['close']
                    adj = q.get('adjclose', [{}])[0].get('adjclose') or cl
                    rec[k] = {time.strftime('%Y-%m-%d', time.gmtime(s)): [c, a]
                              for s, c, a in zip(res['timestamp'], cl, adj) if c and a}
                    rec[k + '_splits'] = len(res.get('events', {}).get('splits', {}))
                except Exception as e:  # noqa: BLE001
                    rec[k] = {}
                    rec[k + '_err'] = str(e)[:60]
                time.sleep(0.25)
            json.dump(rec, open(os.path.join(d, f'{t}.json'), 'w'))
            p, n = sorted(rec['px']), sorted(rec['nav'])
            ok[t] = kind if p and n else ''
            print(f'{kind[:5]} {t:5} precio {len(p):5} {p[0] if p else "-":10}  cartera {len(n):5} {n[0] if n else "-":10} '
                  f'{n[-1] if n else "-":10} splits {rec.get("px_splits")}/{rec.get("nav_splits")}')
    json.dump({t: k for t, k in ok.items() if k}, open(os.path.join(d, '_lista.json'), 'w'), indent=1)
    print('con las dos series:', sum(bool(k) for k in ok.values()), 'de', len(ok))


if __name__ == '__main__':
    which = sys.argv[1]
    d = os.path.join(ROOT, f'.cache_{which}')
    os.makedirs(d, exist_ok=True)
    if which == 'p136':
        cef(d)
    else:
        for t in TK[which]:
            yahoo(t, d)
