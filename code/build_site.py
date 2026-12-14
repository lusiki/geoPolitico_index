"""Refresh the static GitHub Pages explorer, including the offline chart."""
from pathlib import Path
import csv
root = Path(__file__).resolve().parents[1]
s = (root/'data/indices_monthly.csv').read_text(encoding='utf8')
assert '<' not in s and '"' not in s and len(list(csv.DictReader(s.splitlines())))==70
t = (root/'code/explorer.html').read_text(encoding='utf8')
assert t.count('__MONTHLY_CSV__')==1
(root/'docs').mkdir(exist_ok=True)
(root/'docs/index.html').write_text(t.replace('__MONTHLY_CSV__',s.strip()),encoding='utf8',newline='\n')
