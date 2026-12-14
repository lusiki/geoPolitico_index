"""Reproduce story counts and lexical audit from the licensed local v0.3 files.
Usage: python rebuild.py "path/to/data/risk-indices" PRIVATE_FOLDER
Reads the database without modification. Output includes a private sampling key.
Use a restricted output directory outside this public repository.
"""
from pathlib import Path
import sys, json, duckdb, pandas as pd, time
r=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True,parents=True)
c=duckdb.connect(str(r/'risk.duckdb'),read_only=True)
c.execute("set threads=5; set memory_limit='5GB'; set preserve_insertion_order=false")
q=lambda x:c.sql(x).df()
p=json.loads((r.parent.parent/'config/risk/dictionaries/seed-v0.3.json').read_text('utf8'))['patterns']
assert all("'" not in x for x in p.values())
def rx(x,field='w'):return f"regexp_matches({field},'{x}')"
# Redistribute the existing economic terms. Trade, sanctions and remaining terms can overlap.
tr=r"\b(carina|carine|carinu|carinom|carinama|carinsk[a-z]* stop[a-z]*|trgovinsk[a-z]* rat[a-z]*|izvozn[a-z]* zabran[a-z]*|zabran[a-z]* izvoz[a-z]*)\b"
sa=r"\b(sankcij[a-z]*|embarg[a-z]*|zamrzavanj[a-z]* imovin[a-z]*|zamrznut[a-z]* imovin[a-z]*)\b"
su=r"\b(prekid[a-z]* opskrb[a-z]*|energetsk[a-z]* ovisnost[a-z]*)\b"
# Diagnostic only. In trade-war phrases the word rat can independently activate acts.
tw=r"\btrgovinsk[a-z]* rat[a-z]*\b"
def politics(field):
 return f"({rx(p['acts'],field)} or {rx(p['state_attack'],field)} or (({rx(p['threat'],field)} or {rx(p['violence'],field)}) and {rx(p['military_context'],field)}))"
a=time.time()
block=[]
samples=[]
panels=[]
c.execute("""create temp table panel as with mm as (
   select outlet,date_trunc('month',day) m,count(*) filter(geo_denominator>0) as active,sum(geo_denominator) n
   from domain_daily where vintage='revised' and day<'2026-11-01' group by all)
   select outlet from mm group by outlet having count(*)=70 and min(active)>=25 and min(n)>=500""")
assert q("select count(*) n from panel").iloc[0,0]==22
for year in range(2021,2027):
    flt=f"day >= '{year}-01-01' and day < '{min(str(year+1)+'-01-01','2026-11-01')}'"
    c.execute(f"""create or replace temp table src as
       select day,story_key,item_uid,outlet,text_chars,geo_full,threats t,acts a,geoeconomy e,geo h
       from hits where platform='web' and revised_keep and not sport_show and {flt}""")
    c.execute("""create or replace temp table stories as
        select day,story_key,bool_or(h) h,bool_or(geo_full) fullhit,bool_or(t) t,bool_or(a) a,bool_or(e) e
        from src group by day,story_key""")
    print(year,'Rebuilt story proxies',q('select count(*) n,sum(h) nh from stories').values,round(time.time()-a),flush=True)
    # Recover original normalized window. The uppercase SAD prefix in the original code
    # only supplies the actor flag, already imposed by the stored positive flags.
    c.execute(f"""create or replace temp table flagtext as
    with matches as (
    select i.day,i.story_key,i.item_uid,src.outlet,src.t,src.a,src.e,
    regexp_replace(i.title_norm||' '||case when i.text_chars>=300 then left(i.text_norm,1000) else '' end,
    '.{{0,60}}({p['figurative']}).{{0,60}}',' ','g') w
    from (select day,story_key,item_uid,text_chars,title_norm,text_norm from items where platform='web' and {flt}) i
    inner join (select * from src where h) src using(day,story_key,item_uid,text_chars))
    select distinct *,regexp_replace(w,'{tw}',' ','g') wt
    from matches""")
    ck=q("select (select count(*) from src where h) n, count(*) nm, count(distinct item_uid) uid from flagtext").iloc[0]
    print(year,'web matches',ck.to_list(),round(time.time()-a),flush=True)
    assert ck.n==ck.uid==ck.nm
    panel=q(f"""with fg as (
      select day,story_key,outlet,bool_or(e and {rx(tr)}) tr,bool_or(e and {rx(sa)}) sa
      from flagtext group by all), n as (
      select day,outlet,story_key,bool_or(h) h,bool_or(e) e
      from src semi join panel using(outlet) group by all)
      select day,outlet,count(*) eligible,sum(h) as total,sum(e) as economic,
        coalesce(sum(tr or sa),0) as core,coalesce(sum(tr),0) as trade,coalesce(sum(sa),0) as sanctions
      from n left join fg using(day,outlet,story_key) group by day,outlet order by day,outlet""")
    panels.append(panel)
    c.execute(f"""create or replace temp table parts as select day,story_key,
        bool_or(e and {rx(tr)}) tr,bool_or(e and {rx(sa)}) sa,bool_or(e and {rx(su)}) su,
        bool_or(e and {rx(tw)}) tw,
        bool_or(e and {rx(sa)} and regexp_matches(w,'\\b(janaf[a-z]*|jadransk[a-z]* naftovod[a-z]*)\\b')) janaf,
        bool_or((t or a) and {politics('wt')}) keep_pol
        from flagtext group by day,story_key""")
    # Randomized hash order under a fixed salt. Keep only a private key, never news text.
    sample=q("""with labels as (select day, story_key,case when tr and sa then 'both'
        when tr then 'trade' when sa then 'sanctions'
        when h or fullhit then 'other_flag' else 'background' end stratum
        from stories left join parts using(day,story_key)),
        picked as (select *,count(*) over(partition by stratum) population,
            row_number() over(partition by stratum order by sha256(story_key||'HR-2026-12-audit')) k
            from labels)
        select day,story_key,stratum,population, count(*) over(partition by stratum) drawn,
          left(sha256(story_key||'HR-2026-12-blind'),16) blind_id
        from picked where k<=case stratum when 'both' then 10 when 'trade' then 30 when 'sanctions' then 30
            when 'other_flag' then 60 else 70 end""")
    samples.append(sample)
    ff=q("""select day, count(*) eligible, sum(h) as total, sum((t or a) and not e) conflict_only,
       sum(e and not(t or a)) economic_only, sum(e and (t or a)) mixed,
       sum(t and not a) threat_only, sum(a and not t) act_only, sum(t and a) threat_and_act,
       sum(tr) trade, sum(sa) sanctions, sum(janaf) sanctions_janaf, sum(su) supply, sum(tr and sa) trade_and_sanctions,
       sum(tr and (t or a)) trade_mixed, sum(sa and (t or a)) sanctions_mixed,
       sum(e and tw) trade_war, sum(e and tw and (t or a) and not keep_pol) fragile_mixed,
       sum(e and not (tr or sa or su)) other_unmatched
    from stories left join parts using(day,story_key) group by day order by day""")
    for col in ff.columns[1:]:ff[col]=ff[col].fillna(0).astype(int)
    block.append(ff)

    print(year,ff.sum(numeric_only=True).to_dict(),round(time.time()-a),flush=True)
    c.execute('drop table flagtext; drop table src; drop table stories')
audit=pd.concat(samples,ignore_index=True).sort_values('blind_id')
audit['weight']=audit.population/audit.drawn
assert audit.blind_id.is_unique and len(audit)==1200
audit.to_csv(out/'private_key.csv',index=False)
z=pd.concat(block,ignore_index=True)
assert len(z)==2130 and z.day.is_unique and z.other_unmatched.sum()==0
ref=q("select day,regime,geo_denominator,geo,threats,acts,geoeconomy from daily_counts where variant='web_stories' and vintage='revised' and day<'2026-11-01' order by day")
assert (z.day==ref.day).all() and (z.eligible==ref.geo_denominator).all() and (z.total==ref.geo).all()
assert (z.threat_only+z.threat_and_act==ref.threats).all() and (z.act_only+z.threat_and_act==ref.acts).all()
assert (z.economic_only+z.mixed==ref.geoeconomy).all() and (z.total==z.conflict_only+z.economic_only+z.mixed).all()
z.insert(1,'regime',ref.regime)
z.to_csv(out/'story_counts.csv',index=False)
pd.concat(panels).to_csv(out/'outlets.csv',index=False,float_format='%.0f')
q("""select day,geo_denominator eligible,geo as total,geoeconomy economic from daily_counts where
   variant='web_records' and vintage='revised' and day<'2026-11-01' order by day""").to_csv(out/'records.csv',index=False)
print('All daily counts reconcile.',flush=True)
