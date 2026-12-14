"""Run after rebuild.py. Pass the same two arguments. Frozen inputs used, no network."""
from pathlib import Path
import numpy as np,pandas as pd,duckdb,sys,io,zipfile
r=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('results')
ext=r/'external/2026-11-09'
m=r/'macro/macro-20261111-0e98ab8c'
def save(t,name,idx=True):t.to_csv(out/(name+'.csv'),index=idx,float_format='%.8f')
def load(name):return pd.read_csv(out/(name+'.csv'),parse_dates=['day'],index_col='day')
a=load('story_counts')
assert a.index.equals(pd.date_range('2021-01-01','2026-10-31'))
a['economic']=a.economic_only+a.mixed
a['security']=a.conflict_only+a.mixed
a['security_masked']=a.security-a.fragile_mixed
a['threat']=a.threat_only+a.threat_and_act
a['act']=a.act_only+a.threat_and_act
a['sanctions_ex_janaf']=a.sanctions-a.sanctions_janaf
a['core']=a.trade+a.sanctions-a.trade_and_sanctions
a['supply_only']=a.economic-a.core
assert (a.supply_only>=0).all() and (a.supply_only<=a.supply).all()
def monthly(x):
 return x.resample('MS').sum(numeric_only=True).assign(regime=a.regime.resample('MS').first())
def rates(x):
 return x.select_dtypes(include=np.number).div(x.eligible,axis=0)*1000
mth=monthly(a);d=rates(a);u=rates(mth)
pan=load('outlets');pp=pan.groupby(['outlet',pd.Grouper(freq='MS')]).sum()
pnl=rates(pp).unstack(level=0)
assert len(pp)==70*22 and pp.eligible.min()>=500
full=pd.read_csv(m/'monthly_analysis_data.csv',parse_dates=['month'],index_col='month')
assert np.array_equal(full.eligible_news_stories,mth.eligible) and np.array_equal(full.hgr_stories,mth.total)
for col,old in zip(['conflict_only','economic_only','mixed','threat','act'],['geopolitical_stories','geoeconomic_stories','mixed_stories','political_threats','political_acts']):
 assert np.array_equal(full[old],mth[col])
records=rates(monthly(load('records')))
# Identify which calendar days in the earlier re-download were flagged by the separate dictionary.
flag=pd.to_datetime(['2022-01-05','2022-02-03','2022-02-24','2022-03-21','2022-04-04','2022-06-23','2022-08-09'])
omit=rates(monthly(a.drop(flag)))
x=mth[['regime','eligible','core','sanctions','trade','trade_and_sanctions','sanctions_janaf','supply_only','economic','total','conflict_only','economic_only','mixed','fragile_mixed']].copy()
for col in ['core','sanctions','trade','trade_and_sanctions','supply_only','economic','total','security_masked']:
 x[col+'_per1000']=u[col]
for col in ['core','economic','trade','sanctions']:
 x['panel22_'+col+'_per1000']=pnl[col].mean(axis=1)
x['panel22_trade_above_sanctions']=(pnl.trade>pnl.sanctions).sum(axis=1)
x['panel22_sanctions_above_trade']=(pnl.sanctions>pnl.trade).sum(axis=1)
x['records_economic_per1000']=records.economic
x.index.name='month';save(x,'Croatia_monthly')
save(mth,'monthly_counts'); save(a.resample('YS').sum(numeric_only=True),'annual_counts')
save(a.groupby('regime').sum(numeric_only=True),'period_counts')
# Verify the two survey columns using the source workbook.
z=zipfile.ZipFile(ext/'ec_consumers_nsa.zip')
cons=pd.read_excel(io.BytesIO(z.read(z.namelist()[0])),sheet_name='CONSUMER MONTHLY',index_col=0)
cons.index=cons.index.to_period('M').to_timestamp()
for k,col in [(2,'household_expectations'),(4,'economic_expectations')]:
 assert np.allclose(full[col],cons.loc[x.index,'CONS.HR.TOT.'+str(k)+'.B.M'].astype(float))
u['country']=full.economic_expectations
u['household']=full.household_expectations
u['gap']=u.country-u.household
u['Brent']=np.log(full.brent_usd)
ea=pd.read_excel(ext/'ea_gpr.xlsx',sheet_name='MonthlyData',index_col='Date')
tfile=r/'external/split-2026-11-10/tpu_web_latest.xlsx'
tpu=pd.read_excel(tfile,sheet_name='TPU_MONTHLY',index_col='DATE')
g=pd.read_stata(ext/'gpr_monthly.dta').set_index('month')
u['EA_sanctions']=ea['EA Sanctions'];u['EA_GPR']=ea['EA GPR'];u['TPU']=tpu.TPU
u['GPR']=g.GPR
u['panel_core']=pnl.core.mean(axis=1)
u['panel_economic']=pnl.economic.mean(axis=1)
u['panel_trade']=pnl.trade.mean(axis=1)
u['panel_sanctions']=pnl.sanctions.mean(axis=1)
u['records_economic']=records.economic
u['omit7_economic']=omit.economic
u['omit7_sanctions']=omit.sanctions
u['omit7_trade']=omit.trade
u['omit7_security']=omit.security
u['panel_total']=pnl.total.mean(axis=1)
u['records_total']=records.total
u['omit7_total']=omit.total
d['TPU']=pd.read_excel(tfile,sheet_name='TPU_DAILY',index_col='DATE').TPUD_index
d['EA_GPR']=pd.read_excel(ext/'ea_gpr.xlsx',sheet_name='DailyEAGPR',index_col='date')['Daily EA GPR']
gd=pd.read_stata(ext/'gpr_daily.dta');gd.index=pd.to_datetime(gd.DAY.astype(int).astype(str),format='%Y%m%d')
d['GPR']=gd.GPRD
assert not d.isna().any().any() and not u.isna().any().any()
# Analyses of differences never bridge collection periods.
cor=[]
for freq,data,reg,other in [('monthly',u,x.regime,['GPR','EA_GPR','TPU','EA_sanctions','country','household','gap','economic','trade','sanctions','total']),('daily',d,a.regime,['GPR','EA_GPR','TPU'])]:
 for rg in ['R0','R2']:
  z=data[reg==rg]
  for form,j in [('level',z),('change',z.diff().dropna())]:
   for method in ['pearson','spearman']:
    mt=j.corr(method)
    for var in ['total','security','security_masked','economic','economic_only','conflict_only','trade','sanctions','core','mixed','panel_core','sanctions_ex_janaf','threat','act','threat_only','act_only','panel_economic','panel_total','panel_trade','panel_sanctions','records_economic','records_total','omit7_total','omit7_economic','omit7_sanctions','omit7_trade']:
     if var not in j:continue
     for b in other:
      cor.append([freq,rg,form,method,var,b,len(j),mt.at[var,b]])
save(pd.DataFrame(cor,columns='frequency regime form method series benchmark n r'.split()),'correlations',False)
# Matched calendar check. Packages 5-21 from the Council timeline, through 2026-10-31.
# Exclude packages 1-4 clustered around the start of the full-scale invasion.
dates=pd.to_datetime('2022-04-08 2022-06-03 2022-07-21 2022-10-06 2022-12-16 2023-02-25 2023-06-23 2023-12-18 2024-02-23 2024-06-24 2024-12-16 2025-02-24 2025-05-20 2025-07-18 2025-10-23 2026-04-23 2026-07-23'.split())
def window(dt,days,mode):
 ids=pd.date_range(dt,periods=days)
 assert a.loc[ids,'regime'].nunique()==1
 if mode=='all':
  v=a.loc[ids].sum(numeric_only=True)
  return v*1000/v.eligible
 v=pan.loc[ids].groupby('outlet').sum()
 assert (v.eligible>0).all()
 return rates(v).mean()
ev=[]
for i,dt in enumerate(dates,5):
 for mode in ['all','panel']:
  for span in [2,1,3]:
   for shift in [[-7,-14,-21],[-7,-14],[7,14]]:
    if any((dt+pd.Timedelta(days=w) in a.index and a.at[dt+pd.Timedelta(days=w),'regime']!=a.at[dt,'regime']) or (dt+pd.Timedelta(days=w+span-1) not in a.index) for w in shift): continue
    event=window(dt,span,mode)
    ref=pd.concat([window(dt+pd.Timedelta(days=w),span,mode) for w in shift],axis=1).mean(axis=1)
    row=dict(package=i,date=dt.date(),regime=a.at[dt,'regime'],mode=mode,days=span,baseline='_'.join(map(str,shift)))
    for k in ['sanctions','trade','core','economic','total']:
     row.update({k+'_event':event[k],k+'_control':ref[k],k+'_change':event[k]-ref[k]})
    row['sanctions_minus_trade_change']=row['sanctions_change']-row['trade_change']
    ev.append(row)
ev=pd.DataFrame(ev);save(ev,'all_event_windows',False)
e=ev[(ev['mode']=='all')&(ev.days==2)&(ev.baseline=='-7_-14_-21')];save(e,'package_dates',False)
# Secondary paired test. One news variable at a time, native balance points, HAC with L=2.
# Baseline: change in next month's survey vs change in previous complete month's news.
def ols(x,y,L=2):
 X=np.column_stack([np.ones(len(y)),x]); n,k=X.shape
 b=np.linalg.lstsq(X,y,rcond=None)[0]; res=y-X@b
 v=X*res[:,None]; mat=v.T@v
 for lag in range(1,L+1):
  gam=v[lag:].T@v[:-lag];mat+=(1-lag/(L+1))*(gam+gam.T)
 inv=np.linalg.inv(X.T@X); se=np.sqrt(np.clip(np.diag((n/(n-k))*inv@mat@inv),0,None))
 return b[1],se[1],1-res@res/np.sum((y-y.mean())**2)
results=[]
for rg in ['R0','R2']:
 sub=u[x.regime==rg]
 for var,controls in [('security',['GPR']),('total',['GPR']),('core',['GPR','TPU']),('economic',['GPR','TPU']),('sanctions',['EA_sanctions']),('trade',['TPU']),('security_masked',['GPR'])]:
  for label,ctrl in [('alone',[]),('international',controls),('euro_area',['EA_GPR'] if var in ['security','security_masked','total'] else controls+['EA_GPR']),('with_oil',controls+['Brent'])]:
   cols=[var]+ctrl
   dif=sub.diff()
   j=pd.concat([dif[cols].shift(1),dif[['gap','country','household']]],axis=1).dropna()
   for outcome in ['gap','country','household']:
    for L in ([0,2,3] if outcome=='gap' else [2]):
     sd=j[var].std(); X=j[cols].to_numpy(copy=True);X[:,0]/=sd
     beta,se,r2=ols(X,j[outcome].to_numpy(),L)
     loo=[ols(np.delete(X,i,0),np.delete(j[outcome].to_numpy(),i),L)[0] for i in range(len(j))]
     results.append([rg,var,outcome,label,','.join(ctrl),len(j),sd,L,beta,se,beta-1.96*se,beta+1.96*se,r2,min(loo),max(loo)])
save(pd.DataFrame(results,columns='regime news outcome model controls n sd lag beta se lo hi R2 loo_min loo_max'.split()),'survey_models',False)
f=pd.read_csv(m/'forecast_predictions.csv');f=f[(f.target=='economic_expectations')&(f.component=='political_share')]
forecast=[]
for month in ['none']+f.month.tolist():
 v=f[f.month!=month];l=v.ar_error;h=v.augmented_error
 forecast.append([month,len(v),np.sqrt(np.mean(l*l)),np.sqrt(np.mean(h*h)),100*(1-np.sqrt((h@h)/(l@l))),l.abs().mean(),h.abs().mean(),(h.abs()<l.abs()).sum()])
save(pd.DataFrame(forecast,columns='omit n rmse_ar rmse_plus pct_gain mae_ar mae_plus wins'.split()),'forecast_audit',False)
print('All source and survey checks passed.')




# Dependent paired circular block bootstrap. Point estimates are descriptive.
def corr(y,x):
 y=y-y.mean(axis=-1,keepdims=True);x=x-x.mean(axis=-1,keepdims=True)
 return (y*x).sum(axis=-1)/np.sqrt((y*y).sum(axis=-1)*(x*x).sum(axis=-1))
rng=np.random.default_rng(20261214)
rows=[]
for rg in ['R0','R2']:
 v=u[x.regime==rg]
 for form,frame in [('levels',v),('differences',v.diff().dropna())]:
  n=len(frame)
  for length in (3,6):
   ids=(rng.integers(0,n,(5000,(n+length-1)//length,1))+np.arange(length))%n
   ids=ids.reshape(5000,-1)[:,:n]
   for col in ['core','sanctions','trade','panel_core','economic','total','security']:
    l=frame[col].to_numpy();b=frame.EA_sanctions.to_numpy();t=frame.TPU.to_numpy()
    r1=corr(l,b);r2=corr(l,t)
    c1=corr(l[ids],b[ids]);c2=corr(l[ids],t[ids])
    for name,val,sim in [('EA_sanctions',r1,c1),('TPU',r2,c2),('difference',r1-r2,c1-c2)]:
     leave=[corr(np.delete(l,j),np.delete(b,j))*(name!='TPU')+corr(np.delete(l,j),np.delete(t,j))*(1 if name=='TPU' else (-1 if name=='difference' else 0)) for j in range(n)]
     rows.append([rg,col,form,n,length,name,val,*np.quantile(sim,[.025,.975]),min(leave),max(leave)])
save(pd.DataFrame(rows,columns='regime series form n block comparator estimate lo hi loo_min loo_max'.split()),'benchmark_uncertainty',False)
# Leave out entire calendar years to show how the level correlations depend on episodes.
rows=[]
for rg in ['R0','R2']:
 v=u[x.regime==rg]
 for yr in sorted(set(v.index.year)):
  j=v[v.index.year!=yr]
  for col in ['core','sanctions','trade','economic','total','security']:
   rows.append([rg,col,yr,len(j),j[col].corr(j.EA_sanctions),j[col].corr(j.TPU)])
save(pd.DataFrame(rows,columns='regime series omit n EA_sanctions TPU'.split()),'drop_year',False)



# CRS R48549 version 12, table 2, key dates for the trade deficit action (EO 14257).
# First day for each date range, drop repeated dates. No announcement/effective-date selection.
tariff=pd.to_datetime(['2025-'+dt for dt in '02-13 04-02 04-05 04-08 04-09 04-11 05-12 06-16 07-02 07-07 07-31 08-11 08-21 09-04 09-05 10-26 11-04 11-13 11-14 12-04'.split()])
rows=[]
for i,dt in enumerate(tariff):
 for mode in ['all','panel']:
  for span in (1,2,3):
   this=window(dt,span,mode)
   prev=pd.concat([window(dt-pd.Timedelta(days=w),span,mode) for w in [7,14,21]],axis=1).mean(axis=1)
   row=dict(date=dt.date(),mode=mode,days=span,first_in_week=(i==0 or (dt-tariff[i-1]).days>7))
   for k in ['sanctions','trade','core','total']:
    row.update({k+'_event':this[k],k+'_control':prev[k],k+'_change':this[k]-prev[k]})
   rows.append(row)
save(pd.DataFrame(rows),'tariff_dates',False)
# One concise series for reuse. English month fields have identical units in the daily file.
for label,frame in [('monthly',mth),('daily',a)]:
 solo=frame[['regime','eligible','core','sanctions','trade','trade_and_sanctions','sanctions_janaf']].copy()
 for col in ['core','sanctions','trade','trade_and_sanctions']:
  solo[col+'_per1000']=1000*frame[col]/frame.eligible
 if label=='monthly':
  solo['panel22_core_per1000']=x.panel22_core_per1000
  solo['sanctions_leading_outlets']=x.panel22_sanctions_above_trade
  solo['trade_leading_outlets']=x.panel22_trade_above_sanctions
 solo.index.name='month' if label=='monthly' else 'day'
 save(solo,'Croatia_ST_'+label)
