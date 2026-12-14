"""Independent checks against published results, including the paper's main tables."""
from pathlib import Path
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parents[1]
def read(path):
    return pd.read_csv(root/(path+'.csv'))
def close(a,b,tol=1e-6):
    np.testing.assert_allclose(a,b,rtol=0,atol=tol)

x=read('data/indices_monthly').set_index('month')
d=read('data/indices_daily').set_index('day')
c=read('data/monthly_counts').set_index('month')
s=read('data/sanctions_trade_monthly').set_index('month')
assert x.index.equals(pd.date_range('2021-01-01',periods=70,freq='MS').strftime('%Y-%m-%d'))
assert d.index.equals(pd.date_range('2021-01-01',periods=2130).strftime('%Y-%m-%d'))
assert x.index.equals(c.index) and x.index.equals(s.index)
for v in [x,d]:
    assert not v.isna().any().any()
    close(v.hgr_pct,v.security_pct+v.economic_only_pct)
    close(v.security_pct,v.conflict_only_pct+v.mixed_pct)
    close(v.economic_pct,v.economic_only_pct+v.mixed_pct)
    close(v.st_per1000,v.sanctions_per1000+v.trade_per1000-v.trade_and_sanctions_per1000)
    close(v.hgr_index,100*v.hgr_pct/v.hgr_reference_pct)
    close(v.hgr_pct,100*v.hgr_hits/v.eligible)
close(x.hgr_common,100*x.hgr_pct/x.hgr_pct.mean())
close(x.gpr_common,100*x.gpr_pct/x.gpr_pct.mean())
close(x[['hgr_common','gpr_common']].mean(),[100,100])
close(x.st_per1000,s.st_per1000)
close(x[['eligible','hgr_hits']],d.groupby(d.index.str[:7])[['eligible','hgr_hits']].sum())
close(c[['eligible','total','conflict_only','mixed','economic_only','st']].sum(),
      [9137974,537045,462996,33451,40598,72817])
close(c.loc['2025-04-01',['economic_only','trade_economic_only']].astype(float),[3225,3050])
close(x.loc[['2022-03-01','2026-03-01'],['hgr_pct','gpr_pct']],[[23.515355,9.566683],[11.702565,9.903271]])
assert (read('analysis/outlet_comparison').difference_pp>0).sum()==22
res=read('analysis/residuals').set_index('month')
assert 'R1' not in res.regime.to_list() and len(res)==64
close(res.hgr_residual_pp,res.security_residual_pp+res.economic_only_residual_pp)
apr=res.loc['2025-04-01']
assert 0.88<apr.economic_only_residual_pp/apr.hgr_residual_pp<0.89
for rg,level,delta in [('R0',.921035,.923520),('R2',.775023,.806196)]:
    sel=x[x.regime==rg]
    close(sel.hgr_pct.corr(sel.gpr_index),level)
    close(sel.hgr_pct.diff().corr(sel.gpr_index.diff()),delta)
    close(res.loc[res.regime==rg,'hgr_residual_pp'].mean(),0)
models=read('analysis/expectations_models')
def coef(kind,term,outcome='gap'):
    return models.query("model==@kind & term==@term & outcome==@outcome & spec=='global' & hac==2").beta.to_numpy()
close(coef('broad','hgr_pct'),[2.497278,-5.477057])
close(coef('broad','hgr_pct'),coef('broad','hgr_pct','national_q4')-coef('broad','hgr_pct','household_q2'))
close(coef('threat_act','threat_minus_act'),[-3.197194,7.420418])
errors=read('analysis/forecast_errors')
for row in read('analysis/forecast_summary').itertuples():
    f=errors[(errors.period==row.period)&(errors.model==row.model)]
    assert len(f)==row.scored
    close(np.sqrt((f.base_error**2).mean()),row.baseline_rmse)
    close(np.sqrt((f.extended_error**2).mean()),row.extended_rmse)
    assert (f.extended_error.abs()<f.base_error.abs()).sum()==row.wins
events=read('analysis/event_changes')
for key,file in [('EU_packages','package_dates'),('US_tariff_dates','tariff_dates')]:
    orig=read('extensions/sanctions-trade/results/'+file)
    a=orig[(orig['mode']=='all')&(orig.days==2)].set_index('date')
    b=events[events.calendar==key].set_index('date')
    assert a.index.equals(b.index)
    close(a[['trade_change','sanctions_change']],b[['trade_change','sanctions_change']])
html=(root/'docs/index.html').read_text(encoding='utf8')
assert (root/'data/indices_monthly.csv').read_text().strip() in html
assert '__MONTHLY_CSV__' not in html
print('Verified counts, calendars, scales, panel, projections, surveys, forecasts, event windows and explorer data.')
