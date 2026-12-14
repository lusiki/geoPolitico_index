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

# Article extensions. Reconstruct differences from counts and refit the
# full and restricted projections by centring rather than using lstsq.
delta=read('analysis/monthly_changes').set_index('month')
weights=read('analysis/residual_weights')
assert len(delta)==62 and len(weights)==5
assert delta.index[delta.opposite_security==1].tolist()==[
    '2021-12-01','2025-01-01','2025-04-01','2026-02-01']
assert delta.loc[delta.opposite_masked==1].index.difference(
    delta.loc[delta.opposite_security==1].index).tolist()==['2025-05-01']
assert delta.opposite_masked.sum()==5 and delta.opposite_global.sum()==14
sec_opposes_global=delta.security_change_pp*delta.gpr_change_pp<0
assert sec_opposes_global.sum()==12
assert ((delta.opposite_global==1)&~sec_opposes_global).sum()==3
assert delta.index[(delta.opposite_global==0)&sec_opposes_global].tolist()==['2026-02-01']
assert delta.opposite_ex_trade_e.sum()==2
assert delta.loc[delta.opposite_security==1,'hgr_change_pp'].abs().idxmax()=='2025-04-01'
assert (c.fragile_mixed.sum(),c.loc['2025-04-01','fragile_mixed'])==(3085,1005)
assert (c.threat_and_act.sum(),c.threat.sum())==(80937,110897)
for rg,peak in [('R0','2022-03-01'),('R2','2026-03-01')]:
    z=c[c.regime==rg]
    h=100*z.total/z.eligible
    sec=100*z.security/z.eligible
    tr=100*(z.trade-z.trade_mixed)/z.eligible
    data=pd.DataFrame(dict(hgr=h,security=sec,economic_only=h-sec,
                          economic_only_trade=tr,broad_ex_trade_e=h-tr,
                          security_masked=100*z.security_masked/z.eligible,
                          gpr=x.loc[z.index,'gpr_pct']))
    dif=data.diff().iloc[1:]
    a=delta.loc[delta.regime==rg]
    assert a.index.equals(dif.index)
    for k in dif:
        close(dif[k],a[k+'_change_pp'])
    for alias,k in [('security','security'),('masked','security_masked'),
                    ('global','gpr'),('ex_trade_e','broad_ex_trade_e')]:
        close((dif.hgr*dif[k]<0).astype(int),a['opposite_'+alias])
    for row in weights.loc[weights.period==rg].itertuples():
        skip={'full':[], 'omit_peak':[peak], 'omit_april_2025':['2025-04-01']}[row.sample]
        f=data.drop(skip)
        assert row.n==len(f)
        g=x.loc[f.index,'gpr_index']
        u=f-f.mean()-np.outer(g-g.mean(),f.corrwith(g)*f.std()/g.std())
        close([row.security,row.economic_only,row.trade_in_economic_only],
              [u[k].cov(u.hgr)/u.hgr.var() for k in ['security','economic_only','economic_only_trade']])
        close([row.broad_r,row.security_r],[f.hgr.corr(g),f.security.corr(g)])
        close(row.security+row.economic_only,1.)
sv=read('data/inputs/expectations').set_index('month')
gap=(sv.national_q4-sv.household_q2).loc[x.regime=='R2'].diff()
H=x.loc[x.regime=='R2','hgr_pct'].diff().shift().dropna()
G=x.loc[x.regime=='R2','gpr_index'].diff().shift().dropna()
sens=read('analysis/survey_break').set_index('sample')
close(sens.beta,[-5.477057,-5.683217,-6.110389])
for name,dates in [('full',H.index), ('omit_may_2026',H.index[H.index!='2026-05-01']),
                   ('through_april_2026',H.index[H.index<'2026-05-01'])]:
    # Triangular kernel over actual calendar distances, even with a missing month.
    row=sens.loc[name]
    assert len(dates)==row.n
    close(H.std(),row.news_sd_pp)
    X=np.column_stack([np.ones(len(dates)),H.loc[dates]/H.std(),G.loc[dates]])
    t=pd.to_datetime(dates).to_period('M').asi8
    K=np.maximum(0,1-np.abs(t[:,None]-t[None,:])/3)
    b=np.linalg.pinv(X)@gap.loc[dates].to_numpy()
    w=np.linalg.pinv(X)[1]*(gap.loc[dates].to_numpy()-X@b)
    se=np.sqrt(w@K@w*len(t)/(len(t)-3))
    close([row.beta,row.se,row.lo,row.hi],[b[1],se,b[1]-1.96*se,b[1]+1.96*se])
print('Checked 62 changes, residual decompositions and the May 2026 survey sensitivity.')

# Companion comparisons use a different universe (all policy matches, even
# mixed stories). Check every source cell cited in the main manuscript.
pairs=read('analysis/outlet_comparison')
assert (pairs['2022-03_sanctions_minus_trade_per1000']>0).all()
assert (pairs['2025-04_sanctions_minus_trade_per1000']<0).all()
assert (pairs['2025-04_sanctions_minus_trade_per1000']<-200).sum()==2
close(pairs.difference_pp.median(),12.926885)
comp=read('extensions/sanctions-trade/results/benchmark_uncertainty')
levels=comp.query("series=='core' & form=='levels' & block==3").set_index(['regime','comparator'])
for rg,sa,tp in [('R0',.971843,.103934),('R2',.118491,.944976)]:
    close(levels.loc[(rg,'EA_sanctions'),'estimate'],sa)
    close(levels.loc[(rg,'TPU'),'estimate'],tp)
aux=read('extensions/sanctions-trade/results/survey_models')
close(aux.query("regime=='R2' & news=='total' & outcome=='gap' & model=='euro_area' & lag==2").beta,
      [-3.097435])
assert 'data-file="working-paper' not in html
for f in ['working-paper.pdf','working-paper.docx','working-paper.tex','sanctions-trade.pdf']:
    assert f'href="../paper/{f}"' in html and (root/'paper'/f).exists()
print('Checked the companion comparisons and manuscript links in the explorer.')
