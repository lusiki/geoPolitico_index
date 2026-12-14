"""Build local, licensed coder copies. No network. Use --check to test without exporting any text.
python review.py "path/to/data/risk-indices" results [--check]
"""
from pathlib import Path
import sys,duckdb,pandas as pd,html,json
r=Path(sys.argv[1]);out=Path(sys.argv[2])
key=pd.read_csv(out/'private_key.csv',dtype={'blind_id':str},parse_dates=['day'])
c=duckdb.connect(str(r/'risk.duckdb'),read_only=True)
c.execute("set threads=5; set memory_limit='4GB'")
c.register('ids',key[['day','story_key','blind_id']])
c.execute("""create temp table chosen as
 select blind_id,day,story_key,item_uid,text_chars from hits join ids using(day,story_key)
 where platform='web' and revised_keep and not sport_show""")
# Reproduce the original identity tie-break on text length and hash, then expose all eligible copies.
data=c.sql("""with data as (select k.blind_id,i.item_uid,i.title, i.full_text, i.url
  from items i inner join chosen k using(day,story_key,item_uid,text_chars) where i.platform='web')
 select blind_id,item_uid,title,left(full_text,1800) as excerpt from data
 qualify row_number() over(partition by item_uid order by sha256(full_text||title||url))=1
 order by blind_id,item_uid""").df()
assert len(data)==c.sql('select count(*) from chosen').fetchone()[0]
assert set(data.blind_id)==set(key.blind_id) and len(key)==1200
print(len(key),'stories and',len(data),'eligible copies checked')
if '--check' in sys.argv:sys.exit(0)
pages={}
for b,v in data.groupby('blind_id'):
 pages[b]=''.join('<h3>'+html.escape(str(i.title))+'</h3><p>'+html.escape(str(i.excerpt))+'</p>' for i in v.itertuples())
template=Path(__file__).with_name('review_template.html').read_text('utf-8-sig')
for who in ['A','B']:
 order=key.sample(frac=1,random_state=543 if who=='A' else 631).blind_id.to_list()
 doc=template.replace('%%WHO%%',who).replace('%%PAGES%%',json.dumps([[i,pages[i]] for i in order],ensure_ascii=True))
 dest=out/('Local_coder_'+who+'.html')
 if dest.exists():raise FileExistsError(dest)
 dest.write_text(doc,'utf-8')
print("Keep HTML copies local and restricted to authorized coders. Download ratings after each session.")
