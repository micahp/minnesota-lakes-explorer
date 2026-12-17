"""Rebuild launch waters in the standalone game from repository survey counts."""
from pathlib import Path
from collections import Counter
import csv,json,re
root=Path(__file__).resolve().parents[1]
names={'27013300':'Lake Minnetonka','16000100':'Lake Superior','69037800':'Lake Vermilion','11020300':'Leech Lake','48000200':'Mille Lacs Lake'}
waters={k:dict(name=v,counts=Counter(),years=[]) for k,v in names.items()}
with (root/'attached_assets/GLOBAL_CATCH_FILE.CSV').open(encoding='latin1') as f:
 for row in csv.DictReader(f):
  key=row['ID'].strip('="').zfill(8)
  if key not in waters:continue
  n=float(row['TOTAL_CATCH'] or 0)
  if n<=0:continue
  assert n.is_integer()
  lake=waters[key]
  lake['counts'][row['SPECIES_CODE']]+=int(n)
  lake['years'].append(int(row['SURVEY_DATE'][:4]))
# MN DNR summer creel report, 2024, summary. Two lake trout forms combined.
sup=waters['16000100']
assert not sup['counts'], 'Reconcile new Superior surveys with external source'
sup.update(counts={'lake trout':45653+676,'coho salmon':2354,'pink salmon':1629,'chinook salmon':633},years=[2024],creel=True)
for lake in waters.values():
 years=lake.pop('years')
 lake['period']=str(min(years))+'–'+str(max(years)) if min(years)!=max(years) else str(min(years))
 lake['counts']=dict(sorted(lake['counts'].items(),key=lambda item:-item[1]))
 print(lake['name'],lake['period'],sum(lake['counts'].values()),len(lake['counts']))
page=root/'fishing-game/index.html'
out,n=re.subn(r'^const waters=.*$',lambda _: 'const waters='+json.dumps(waters,ensure_ascii=False)+';',page.read_text(),flags=re.M)
assert n==1
page.write_text(out)
