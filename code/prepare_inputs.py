"""Optional import from the licensed workstation. The default replication never calls this.

Usage: python code/prepare_inputs.py PATH_TO_RISK_INDICES PRIVATE_REBUILD_OUTPUT NEW_DIRECTORY
Consume numeric daily counts from extensions/validation/rebuild.py. Do not copy the
private directory to a repository. Only the six whitelisted aggregate tables are written.
"""
import json
import hashlib
from pathlib import Path
import sys
import io
import zipfile
import pandas as pd
import numpy as np

source, built, dest = map(Path, sys.argv[1:4])
dest.mkdir(exist_ok=True, parents=True)
frozen = source / 'external' / '2026-11-09'
meta = {row['file'].split(chr(92))[-1]: row for row in json.loads((frozen/'manifest.json').read_text('utf-8-sig'))}
for name in ['gpr_monthly.dta','gpr_daily.dta','ec_consumers_nsa.zip']:
    assert hashlib.sha256((frozen/name).read_bytes()).hexdigest() == meta[name]['sha256']

def save(df, name):
    assert df.index.is_unique or name == 'panel_monthly'
    assert not df.isna().any().any()
    df.to_csv(dest/(name+'.csv'), float_format='%.10f', lineterminator='\n')

def read(name):
    return pd.read_csv(built/(name+'.csv'), parse_dates=['day'], index_col='day')

x = read('story_counts')
dates = pd.date_range('2021-01-01','2026-10-31')
assert x.index.equals(dates)
months = pd.date_range('2021-01-01','2026-10-01',freq='MS')
cols = ('regime eligible total conflict_only economic_only mixed threat_only act_only threat_and_act '
        'trade sanctions sanctions_janaf supply trade_and_sanctions trade_mixed sanctions_mixed '
        'trade_war fragile_mixed').split()
save(x[cols], 'croatia_counts')
save(read('records')[['eligible','total','economic']], 'record_counts')
panel = read('outlets')
panel['active_days'] = (panel.eligible>0).astype(int)
# Use anonymous row labels. Fixed random permutation of the 22 source positions.
names = sorted(panel.outlet.unique())
assert len(names)==22
ids = dict(zip(names, ['P%02d'%i for i in np.random.default_rng(4113).permutation(np.arange(1,23))]))
panel['panel_id'] = panel.outlet.map(ids)
pm = panel.groupby([pd.Grouper(freq='MS'),'panel_id'])[['active_days','eligible','total','economic','core','trade','sanctions']].sum()
pm.index.names = ['month','panel_id']
assert len(pm)==1540 and pm.active_days.min()>=25 and pm.eligible.min()>=500
save(pm, 'panel_monthly')

global_m = pd.read_stata(frozen/'gpr_monthly.dta').set_index('month')
base = global_m.loc['1985':'2019','SHARE_GPR'].astype(float).mean()
g = global_m.loc[months,['GPR','GPRT','GPRA','SHARE_GPR','N10']].astype(float)
g['GPR_reference_pct'] = base
g['N10'] = g.N10.astype(int)
save(g.rename_axis('month'), 'gpr_monthly')
global_d = pd.read_stata(frozen/'gpr_daily.dta')
global_d.index = pd.to_datetime(global_d.DAY.astype(int).astype(str),format='%Y%m%d')
gd = global_d.loc[dates,['GPRD','GPRD_THREAT','GPRD_ACT','N10D']].astype(float)
gd['N10D']=gd.N10D.astype(int)
save(gd.rename_axis('day'), 'gpr_daily')

with zipfile.ZipFile(frozen/'ec_consumers_nsa.zip') as z:
    s = pd.read_excel(io.BytesIO(z.read(z.namelist()[0])), sheet_name='CONSUMER MONTHLY',index_col=0)
s.index = s.index.to_period('M').to_timestamp()
s = s.loc[months,['CONS.HR.TOT.4.B.M','CONS.HR.TOT.2.B.M']].astype(float)
s.columns = ['national_q4','household_q2']
save(s.rename_axis('month'), 'expectations')
print('Wrote six aggregate inputs to',dest)
