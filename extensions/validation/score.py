"""Compare completed independent reviews and score adjudicated ratings.
python score.py results ocjene-A.json ocjene-B.json [resolved.csv]
No text or names are needed. Supply a resolved.csv copied from the comparison with the three final columns filled.
"""
import numpy as np,pandas as pd,sys,json
from pathlib import Path
out=Path(sys.argv[1])
key=pd.read_csv(out/'private_key.csv',dtype={'blind_id':str}).set_index('blind_id')
assert key.index.is_unique and len(key)==1200
fields=['trade','sanctions','link']
def read(p,coder):
 d=json.loads(Path(p).read_text('utf-8-sig'))
 if d['who']!=coder or set(d['ans'])!=set(key.index):raise ValueError(f'Incomplete or mismatched file for {coder}')
 df=pd.DataFrame.from_dict(d['ans'],orient='index').loc[key.index,fields]
 for k in fields:
  if not df[k].isin(list('01?' if k=='link' else '012?')).all():raise ValueError(f'Missing labels for {coder}, {k}')
 return df
a=read(sys.argv[2],'A');b=read(sys.argv[3],'B')
v=a.add_suffix('_A').join(b.add_suffix('_B'))
rows=[]
for k in fields:
 v['final_'+k]=a[k].where((a[k]==b[k])&(a[k]!='?'),'')
 for part,w in [('sample',np.ones(len(key))),('weighted',key.weight)]:
  w=w/w.sum();po=np.sum(w*(a[k]==b[k]))
  pe=sum(np.sum(w*(a[k]==c))*np.sum(w*(b[k]==c)) for c in set(a[k])|set(b[k]))
  rows.append([k,part,po,(po-pe)/(1-pe) if pe<1 else None,int((v['final_'+k]=='').sum())])
pd.DataFrame(rows,columns=['topic','basis','agreement','kappa_including_uncertain','resolve']).to_csv(out/'agreement.csv',index=False)
v.to_csv(out/'comparison.csv')
if len(sys.argv)<5:
 print('Adjudicate disagreements and uncertainty in a copy named resolved.csv. Preserve ID strings.')
 sys.exit(0)
f=pd.read_csv(sys.argv[4],dtype=str).set_index('blind_id')
assert f.index.is_unique and set(f.index)==set(key.index)
f=f.loc[key.index]
for k in fields:
 if not f['final_'+k].isin(list('01' if k=='link' else '012')).all():raise ValueError(f'Unresolved {k}. Verify full text and adjudicate.')
def metrics(w,p,y):
 tp=w[y&p].sum();pos=w[p].sum();actual=w[y].sum()
 return np.array([tp/pos if pos else np.nan,tp/actual if actual else np.nan])
rand=np.random.default_rng(20261214)
groups=list(key.groupby([key.day.str[:4],key.stratum]).indices.values())
weights=key.weight.to_numpy()
res=[]
for label,targets in [('trade',['trade']),('sanctions',['sanctions']),('core',['trade','sanctions'])]:
 pred=key.stratum.isin(targets+['both']).to_numpy()
 for th in [1,2]:
  y=(f[['final_'+k for k in targets]].astype(int).max(axis=1)>=th).to_numpy()
  point=metrics(weights,pred,y)
  boot=[]
  for j in range(1500):
   ix=np.concatenate([rand.choice(g,len(g)) for g in groups])
   boot.append(metrics(weights[ix],pred[ix],y[ix]))
  lo,hi=np.nanpercentile(boot,[2.5,97.5],axis=0)
  res.append([label,th,int(pred.sum()),int((y&~pred).sum()),*point,lo[0],hi[0],lo[1],hi[1]])
pd.DataFrame(res,columns='measure minimum_rating raw_positive raw_missed precision recall p_lo p_hi r_lo r_hi'.split()).to_csv(out/'validity.csv',index=False)
print('Intervals resample within strata. If misses are rare the bootstrap can understate recall uncertainty. Report stratum counts and exact binomial bounds too.')
