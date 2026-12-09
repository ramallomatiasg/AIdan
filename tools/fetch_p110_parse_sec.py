"""P110 — parsea los zips de la SEC (Insider Transactions Data Sets) a compras en mercado abierto.
Salida: .cache_p110/purchases.csv (symbol, owner, trans_date, filing_date). Solo lectura de los zips; sin retornos."""
import io
import os
import sys
import zipfile

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, '.cache_p110', 'sec')
rows = []
for f in sorted(os.listdir(D)):
    if not f.endswith('.zip'):
        continue
    z = zipfile.ZipFile(os.path.join(D, f))
    rd = lambda n, cols: pd.read_csv(io.BytesIO(z.read(n)), sep='\t', usecols=lambda c: c in cols, dtype=str,
                                      encoding='latin-1', on_bad_lines='skip')
    sub = rd('SUBMISSION.tsv', {'ACCESSION_NUMBER', 'FILING_DATE', 'ISSUERTRADINGSYMBOL', 'DOCUMENT_TYPE'})
    sub = sub[sub['DOCUMENT_TYPE'].isin(['4', '4/A'])]
    tr = rd('NONDERIV_TRANS.tsv', {'ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_ACQUIRED_DISP_CD'})
    tr = tr[(tr['TRANS_CODE'] == 'P') & (tr['TRANS_ACQUIRED_DISP_CD'] == 'A')]
    ro = rd('REPORTINGOWNER.tsv', {'ACCESSION_NUMBER', 'RPTOWNERCIK'})
    m = tr.merge(sub, on='ACCESSION_NUMBER').merge(ro, on='ACCESSION_NUMBER')
    m = m[['ISSUERTRADINGSYMBOL', 'RPTOWNERCIK', 'TRANS_DATE', 'FILING_DATE']].dropna()
    m['q'] = f[:6]
    rows.append(m)
    print(f, len(m), file=sys.stderr)
out = pd.concat(rows)
out['ISSUERTRADINGSYMBOL'] = out['ISSUERTRADINGSYMBOL'].str.upper().str.strip().str.replace('.', '-', regex=False)
out['TRANS_DATE'] = pd.to_datetime(out['TRANS_DATE'], format='%d-%b-%Y', errors='coerce')
out['FILING_DATE'] = pd.to_datetime(out['FILING_DATE'], format='%d-%b-%Y', errors='coerce')
out = out.dropna().drop_duplicates()
out.to_csv(os.path.join(ROOT, '.cache_p110', 'purchases.csv'), index=False)
print(len(out), out['TRANS_DATE'].min(), out['TRANS_DATE'].max())
