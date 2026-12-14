"""Read-only comparison of local copies of the external sources with the frozen CSVs.

Usage: python code/check_sources.py MONTHLY.dta DAILY.dta CONSUMER.zip
The first two files change over time. Do not silently replace the paper's data.
"""
import argparse
import hashlib
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


def compare(name, source, path, key=None):
    frozen = pd.read_csv(DATA/'inputs'/(name+'.csv'), index_col=0, parse_dates=[0])
    aligned = source.loc[frozen.index, frozen.columns].astype(float)
    if not aligned.index.equals(frozen.index) or aligned.isna().any().any():
        raise ValueError(f'Incomplete or duplicate dates in {name}')
    gap = (aligned - frozen).abs()
    changed = gap.gt(1e-6).any(axis=1)
    print(name, 'SHA-256', hashlib.sha256(path.read_bytes()).hexdigest())
    print('Changed dates:', int(changed.sum()), 'of', len(frozen))
    print('Largest absolute differences:', gap.max().round(6).to_dict())
    if not key:
        np.testing.assert_allclose(frozen, aligned, rtol=0, atol=1e-6)
        return
    freq = 'monthly' if key == 'GPR' else 'daily'
    x = pd.read_csv(DATA/('indices_'+freq+'.csv'),index_col=0,parse_dates=[0])
    if freq=='monthly':
        print('Revised months:', ', '.join(gap.index[changed].strftime('%Y-%m')))
    for rg in ['R0','R2']:
        h = x.loc[x.regime==rg,'hgr_pct']
        print(f'{rg} correlation with Croatian broad share, frozen {h.corr(frozen[key]):.6f}, '
              f'comparison {h.corr(aligned[key]):.6f}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['monthly','daily','survey']:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    m = pd.read_stata(args.monthly).set_index('month')
    m['GPR_reference_pct'] = m.loc['1985':'2019','SHARE_GPR'].astype(float).mean()
    compare('gpr_monthly',m,args.monthly,'GPR')
    d = pd.read_stata(args.daily)
    d.index = pd.to_datetime(d.DAY.astype(int).astype(str),format='%Y%m%d')
    compare('gpr_daily',d,args.daily,'GPRD')
    with ZipFile(args.survey) as z:
        book = z.read('consumer_total_nsa_nace2.xlsx')
    s = pd.read_excel(BytesIO(book),sheet_name='CONSUMER MONTHLY',index_col=0)
    s.index = s.index.to_period('M').to_timestamp()
    s = s.rename(columns={'CONS.HR.TOT.4.B.M':'national_q4','CONS.HR.TOT.2.B.M':'household_q2'})
    compare('expectations',s,args.survey)


if __name__ == '__main__':
    main()
