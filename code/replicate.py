"""Reproduce the two index downloads and the working paper from public aggregates.
Python 3.11+, pandas and NumPy. No API, licensed files or network required.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT/'data', ROOT/'analysis'
OUT.mkdir(exist_ok=True)
days = pd.date_range('2021-01-01', '2026-10-31', name='day')
months = pd.date_range(days[0], days[-1], freq='MS', name='month')
peaks = {'R0':pd.Timestamp('2022-03-01'), 'R2':pd.Timestamp('2026-03-01')}

def read(name, calendar):
    f = pd.read_csv(DATA/'inputs'/(name+'.csv'), index_col=0, parse_dates=[0])
    assert f.index.equals(calendar) and not f.isna().any().any(), name
    return f

def write(df, file, index=True):
    df.to_csv(file, index=index, float_format='%.8f', lineterminator='\n')

def save(rows, name):
    write(pd.DataFrame(rows), OUT/(name+'.csv'),False)

def scale(s):
    return 100*s/s.mean()

# Calculation starts with counts, including the intersections of the flags.
c = read('croatia_counts',days)
r = read('record_counts',days)
g = read('gpr_monthly',months)
gd = read('gpr_daily',days)
s = read('expectations',months)
assert (c.regime == np.where(days<'2024-01-01','R0',np.where(days<'2024-07-01','R1','R2'))).all()
assert (c.eligible>0).all() and (c.total<=c.eligible).all()
assert (c.total==c.conflict_only+c.mixed+c.economic_only).all()
assert (c.conflict_only+c.mixed==c.threat_only+c.act_only+c.threat_and_act).all()
c['security'] = c.conflict_only+c.mixed
c['threat'] = c.threat_only+c.threat_and_act
c['act'] = c.act_only+c.threat_and_act
c['economic'] = c.economic_only+c.mixed
c['st'] = c.sanctions+c.trade-c.trade_and_sanctions
c['supply_only'] = c.economic-c.st
c['trade_economic_only'] = c.trade-c.trade_mixed
c['security_masked'] = c.security-c.fragile_mixed
assert c.supply_only.between(0,c.supply).all() and c.trade_economic_only.between(0,c.economic_only).all()
assert (c.drop(columns='regime')>=0).all().all()
daily_share = 100*c.total/c.eligible
ref0 = daily_share.loc['2021':'2023'].mean()
ref2 = daily_share.loc['2024-07':'2025-12'].mean()
m = c.resample('MS').sum(numeric_only=True).rename_axis('month')
m.insert(0,'regime',c.regime.resample('MS').first())
assert m.eligible.sum()==9137974 and r.eligible.sum()==9924344
assert np.allclose(g.GPR,100*g.SHARE_GPR/g.GPR_reference_pct,atol=.0001)
s['gap'] = s.national_q4-s.household_q2

def series(df):
    v = df[['regime','eligible']].copy()
    v['hgr_hits'] = df.total
    v['hgr_pct'] = 100*df.total/df.eligible
    v['hgr_reference_pct'] = np.where(df.regime=='R0',ref0,ref2)
    v['hgr_index'] = 100*v.hgr_pct/v.hgr_reference_pct
    for col in ['security','threat','act','economic','conflict_only','economic_only','mixed','security_masked']:
        v[col+'_pct'] = 100*df[col]/df.eligible
    for col in ['st','sanctions','trade','trade_and_sanctions']:
        v[col+'_per1000'] = 1000*df[col]/df.eligible
    return v

x = series(m)
x['hgr_common'] = scale(x.hgr_pct)
x['gpr_common'] = scale(g.SHARE_GPR)
x['gpr_index'],x['gpr_pct'],x['gprt_index'],x['gpra_index'] = g.GPR,g.SHARE_GPR,g.GPRT,g.GPRA
x = x[['regime','hgr_common','gpr_common','hgr_index','gpr_index','hgr_pct','gpr_pct']+
      [k for k in x if k not in ['regime','hgr_common','gpr_common','hgr_index','gpr_index','hgr_pct','gpr_pct']]]
d = series(c)
d['gprd_index'], d['gprd_threat'], d['gprd_act'] = gd.GPRD, gd.GPRD_THREAT, gd.GPRD_ACT
write(x, DATA/'indices_monthly.csv')
write(d, DATA/'indices_daily.csv')
write(m, DATA/'monthly_counts.csv')

panel = pd.read_csv(DATA/'inputs/panel_monthly.csv',parse_dates=['month'])
assert not panel.duplicated(['month','panel_id']).any()
assert all(panel.groupby('month').size()==22) and panel.panel_id.nunique()==22
assert panel.active_days.min()>=25 and panel.eligible.min()>=500
p = panel.set_index(['month','panel_id'])
pr = p[['total','trade','sanctions','economic','core']].div(p.eligible,axis=0)*100
pmean = pr.groupby(level=0).mean()
assert pmean.index.equals(months)
wide = pr.total.unstack()
compare = pd.DataFrame({'mar2022_hgr_pct':wide.loc['2022-03-01'],'mar2026_hgr_pct':wide.loc['2026-03-01']})
compare['difference_pp'] = compare.mar2022_hgr_pct-compare.mar2026_hgr_pct
for t in ['2022-03-01','2025-04-01']:
    q = pr.loc[t]
    compare[t[:7]+'_sanctions_minus_trade_per1000'] = 10*(q.sanctions-q.trade)
write(compare,OUT/'outlet_comparison.csv')
st = m[['regime','eligible','st','sanctions','trade','trade_and_sanctions','sanctions_janaf']].copy()
st = st.join(x.filter(like='_per1000'))
st['panel22_st_per1000'] = 10*pmean.core
st['sanctions_leading_outlets'] = (pr.sanctions>pr.trade).groupby(level=0).sum()
st['trade_leading_outlets'] = (pr.sanctions<pr.trade).groupby(level=0).sum()
write(st, DATA/'sanctions_trade_monthly.csv')

# Dependence, ranks and influence diagnostics. Do not mix collection regimes.
v = x.copy()
v['panel_pct'] = pmean.total
rc = r.resample('MS').sum()
v['records_pct'] = 100*rc.total/rc.eligible
v['economic_only_trade_pct'] = 100*m.trade_economic_only/m.eligible
write(v.loc[['2022-03-01','2023-10-01','2025-03-01','2025-04-01','2026-03-01']], OUT/'episodes.csv')
def pc(a,b):
    a = a-a.mean(axis=-1,keepdims=True)
    b = b-b.mean(axis=-1,keepdims=True)
    den = np.sqrt((a*a).sum(axis=-1)*(b*b).sum(axis=-1))
    return np.divide((a*b).sum(axis=-1),den,out=np.full_like(den,np.nan),where=den>0)
rng = np.random.default_rng(20261214)
rows, draws, fits, directions = [], [], [], []
cols = ['hgr_pct','security_pct','security_masked_pct','economic_only_pct','threat_pct','act_pct',
        'panel_pct','records_pct','sanctions_per1000','trade_per1000']
for rg,peak in peaks.items():
    u = v[v.regime==rg]
    daily = d[d.regime==rg]
    for frequency,df,ys,bench in [('monthly',u[cols+['gpr_index']],cols,'gpr_index'),
                                  ('daily',daily[['hgr_pct','security_pct','gprd_index']],['hgr_pct','security_pct'],'gprd_index')]:
        for spec,z in [('level',df),('change',df.diff().dropna())]:
            for col in ys:
                a,b = z[col],z[bench]
                rows.append(dict(period=rg,frequency=frequency,form=spec,series=col,n=len(z),
                    pearson=a.corr(b),spearman=a.rank().corr(b.rank()),
                    without_peak=a.drop(peak).corr(b.drop(peak)) if frequency=='monthly' and spec=='level' else np.nan))
    for spec,z in [('level',u),('change',u[cols+['gpr_index']].diff().dropna())]:
        n = len(z)
        a,b,world = [z[k].to_numpy() for k in ['hgr_pct','security_pct','gpr_index']]
        for length in (3,6):
            starts = rng.integers(0,n,(5000,(n+length-1)//length,1))
            ids = ((starts+np.arange(length))%n).reshape(5000,-1)[:,:n]
            aa,bb = pc(a[ids],world[ids]),pc(b[ids],world[ids])
            for term,estimate,sims in [('broad',pc(a,world),aa),('security',pc(b,world),bb),
                                        ('security_minus_broad',pc(b,world)-pc(a,world),bb-aa)]:
                lo,hi = np.nanquantile(sims,[.025,.975])
                draws.append(dict(period=rg,form=spec,block=length,quantity=term,estimate=float(estimate),
                                  p025=lo,p975=hi,valid=int(np.isfinite(sims).sum())))
    # Same regressor and observations in each projection preserve exact additivity.
    X = np.column_stack([np.ones(len(u)),u.gpr_index])
    residuals = {}
    for y in ['hgr_pct','security_pct','economic_only_pct']:
        beta = np.linalg.lstsq(X,u[y],rcond=None)[0]
        residuals[y] = u[y]-X@beta
        fits.append(dict(period=rg,series=y,n=len(u),intercept=beta[0],slope_per_100_gpr=100*beta[1],
                         r2=u[y].corr(u.gpr_index)**2))
    loc = pd.DataFrame(residuals)
    assert np.allclose(loc.hgr_pct, loc.security_pct+loc.economic_only_pct)
    loc.columns = ['hgr_residual_pp','security_residual_pp','economic_only_residual_pp']
    loc.insert(0,'regime',rg)
    directions.append(loc)
save(rows,'correlations')
save(draws,'bootstrap')
save(fits,'projections')
write(pd.concat(directions),OUT/'residuals.csv')

# Change in balance in t against news changes in t-1, all within the same period.
# Standardise the domestic change over the estimation rows. Compare a shock of
# one observed SD, holding the global movement fixed. Keep outcomes in points.
def fit(X,y,lag=2,dates=None):
    n,k=X.shape
    assert np.linalg.matrix_rank(X)==k
    b=np.linalg.lstsq(X,y,rcond=None)[0]
    e=y-X@b
    score=X*e[:,None]
    if dates is not None:
        # Preserve calendar spacing when an episode has been removed.
        time=dates.to_period("M").asi8
        full=np.zeros((time.max()-time.min()+1,k))
        full[time-time.min()]=score
        score=full
    S=score.T@score
    for j in range(1,lag+1):
        C=score[j:].T@score[:-j]
        S+=(1-j/(lag+1))*(C+C.T)
    A=np.linalg.inv(X.T@X)
    V=(n/(n-k))*A@S@A
    return b, V, 1-e@e/np.sum((y-y.mean())**2)

models, forecasts, errors = [], [], []
for rg,peak in peaks.items():
    sub = x.loc[x.regime==rg].join(s)
    dif = sub.select_dtypes('number').diff()
    for target in ['gap','national_q4','household_q2']:
        for kind,names in [('broad',['hgr_pct']),('security',['security_pct']),
                           ('masked',['security_masked_pct']),('economic_only',['economic_only_pct']),
                           ('both',['security_pct','economic_only_pct']),('threat_act',['threat_pct','act_pct'])]:
            df = dif[names+['gpr_index']].shift(1).copy()
            df['change'] = dif[target]
            df['lag_change'] = dif[target].shift(1)
            df = df.dropna()
            sd = df[names].std()
            df[names] = df[names]/sd
            for spec in ['unadjusted','global','global_ar','omit_peak_pairs']:
                controls = [] if spec=='unadjusted' else ['gpr_index']
                if spec=='global_ar':
                    controls += ['lag_change']
                # With t-1 predictors, both March and April news changes use the March reading.
                # Remove all rows whose outcome or predictor differences involve March.
                mask = ~df.index.isin(pd.date_range(peak,periods=3,freq='MS'))
                h = df[mask] if spec=='omit_peak_pairs' else df
                X = np.column_stack([np.ones(len(h)),h[names+controls]])
                y = h.change.to_numpy()
                for lag in ([0,2,3] if spec=='global' else [2]):
                    b,V,r2 = fit(X,y,lag,h.index)
                    for j,name in enumerate(names+(['threat_minus_act'] if kind=='threat_act' else [])):
                        L = np.zeros(len(b))
                        if name=='threat_minus_act':
                            L[1:3]=[1,-1]
                        else:
                            L[1+j]=1
                        coef,se = L@b,np.sqrt(max(0,L@V@L))
                        models.append(dict(period=rg,model=kind,term=name,outcome=target,spec=spec,hac=lag,
                            n=len(y),news_sd_pp=sd.get(name,np.nan),beta=coef,se=se,lo=coef-1.96*se,
                            hi=coef+1.96*se,r2=r2))
                if spec=='global_ar' and kind in ['broad','security'] and target=='gap':
                    # Expanding-window comparison on revised data. No future target is used.
                    # Use original news units so no future standardisation is needed.
                    raw_news=dif[names[0]].shift(1).loc[df.index]
                    alt = np.column_stack([np.ones(len(y)),df[['gpr_index','lag_change']],raw_news])
                    loss=[]
                    for i in range(14,len(y)):
                        e=[]
                        for xx in (alt[:,:-1],alt):
                            pred=xx[i]@np.linalg.lstsq(xx[:i],y[:i],rcond=None)[0]
                            e.append(y[i]-pred)
                        loss.append(e)
                        errors.append(dict(period=rg,model=kind,month=df.index[i].date(),actual=y[i],
                                           base_error=e[0],extended_error=e[1]))
                    l=np.array(loss)
                    base,extended = np.sqrt(np.mean(l**2,axis=0))
                    forecasts.append(dict(period=rg,model=kind,initial_train=14,scored=len(l),
                        baseline_rmse=base,extended_rmse=extended,rmse_gain_pct=100*(1-extended/base),
                        baseline_mae=abs(l[:,0]).mean(),extended_mae=abs(l[:,1]).mean(),
                        wins=int((abs(l[:,1])<abs(l[:,0])).sum())))
save(models,'expectations_models')
save(forecasts,'forecast_summary')
save(errors,'forecast_errors')

# Check the event calendar in the companion note. Compare each two-day window
# with the mean of equivalent windows one, two and three weeks earlier.
events=pd.read_csv(ROOT/'extensions/sanctions-trade/calendar.csv',parse_dates=['date'])
event_stats=[]
for e in events.itertuples():
    row={'date':e.date.date(),'calendar':e.calendar}
    for topic in ['trade','sanctions','st','total']:
        def stat(offset):
            w=c.loc[pd.date_range(e.date-pd.Timedelta(days=offset),periods=2)]
            assert w.regime.nunique()==1
            return 1000*w[topic].sum()/w.eligible.sum()
        row[topic+'_change']=stat(0)-np.mean([stat(7),stat(14),stat(21)])
    event_stats.append(row)
save(event_stats,'event_changes')
print('Replicated',len(d),'days,',len(x),'months,',int(m.eligible.sum()),'story groups and',len(panel),'outlet-months.')
print('All',int((compare.difference_pp>0).sum()),'outlets with higher HGR shares in March 2022 than March 2026.')

# Additional checks for the manuscript. Keep the v0.1.0 outputs intact.
changes, contributions, cuts = [], [], []
for rg, peak in peaks.items():
    sub = v.loc[v.regime == rg].join(s)
    rates = sub[['hgr_pct', 'security_pct', 'economic_only_pct', 'economic_only_trade_pct',
                 'security_masked_pct', 'gpr_pct']].copy()
    rates['broad_ex_trade_e_pct'] = rates.hgr_pct - rates.economic_only_trade_pct
    change = rates.diff().iloc[1:].rename(columns=lambda k: k.replace('_pct', '_change_pp'))
    change.insert(0, 'regime', rg)
    for label, field in [('security', 'security'), ('masked', 'security_masked'),
                         ('global', 'gpr'), ('ex_trade_e', 'broad_ex_trade_e')]:
        change['opposite_' + label] = (change.hgr_change_pp * change[field + '_change_pp'] < 0).astype(int)
    changes.append(change)

    # For components S and E, cov(u_j,u_H)/var(u_H) sums to one. The
    # trade subset of E is nested and must not be added a second time.
    omit = pd.Timestamp('2025-04-01') if rg == 'R2' else None
    for sample, z in [('full', sub), ('omit_peak', sub.drop(peak))] + (
            [('omit_april_2025', sub.drop(omit))] if omit is not None else []):
        X = np.column_stack([np.ones(len(z)), z.gpr_index])
        Y = z[['hgr_pct', 'security_pct', 'economic_only_pct', 'economic_only_trade_pct']].to_numpy()
        U = Y - X @ np.linalg.lstsq(X, Y, rcond=None)[0]
        weight = (U.T @ U[:, 0]) / (U[:, 0] @ U[:, 0])
        assert np.isclose(weight[1]+weight[2], 1)
        contributions.append(dict(period=rg, sample=sample, n=len(z),
            security=weight[1], economic_only=weight[2], trade_in_economic_only=weight[3],
            broad_r=z.hgr_pct.corr(z.gpr_index), security_r=z.security_pct.corr(z.gpr_index)))

    # Commission's Oct 2026 release revised earlier Croatian balances for
    # a collection change in May. All rows here use that same vintage and
    # the full-period SD, including when we restrict the end of the sample.
    if rg == 'R2':
        dif = sub[['gap', 'hgr_pct', 'gpr_index']].diff()
        design = dif[['hgr_pct', 'gpr_index']].shift().join(dif.gap).dropna()
        sigma = design.hgr_pct.std()
        boundary = pd.Timestamp('2026-05-01')
        for sample, z in [('full', design), ('omit_may_2026', design.drop(boundary)),
                          ('through_april_2026', design.loc[design.index < boundary])]:
            X = np.column_stack([np.ones(len(z)), z.hgr_pct / sigma, z.gpr_index])
            b, V, r2 = fit(X, z.gap.to_numpy(), 2, z.index)
            se = np.sqrt(V[1, 1])
            cuts.append(dict(period=rg, sample=sample, n=len(z), news_sd_pp=sigma, beta=b[1],
                             se=se, lo=b[1]-1.96*se, hi=b[1]+1.96*se, r2=r2))
write(pd.concat(changes), OUT/'monthly_changes.csv')
save(contributions, 'residual_weights')
save(cuts, 'survey_break')
print('Computed within-period changes, residual weights and survey collection checks.')
