import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request,urlopen
from statistics import median
from hashlib import sha256
out=Path('交付/V18_视觉验收/19.3b-r3')
cache=Path('../website-cache/tmp/19.3b-r3')
read=lambda p: json.loads(p.read_text('utf-8-sig'))
save=lambda p,d: p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
origin='http://127.0.0.1:4491/'
def size(path):
 with urlopen(Request(origin+path,headers={'Accept-Encoding':'br'},method='HEAD')) as r:return int(r.headers['Content-Length'])
raw=read(out/'formal/g1-final.json')
wire=read(out/'formal/font-requests.json')
base=read(out.parent/'19.3a/metrics.json')
manifest=read(Path('site/dist/.vite/manifest.json'))
visited=set()
def visit(k):
 if k in visited:return
 visited.add(k)
 for c in manifest[k].get('imports',[]):visit(c)
visit('index.html')
static=[manifest[k]['file'] for k in sorted(visited)]
forbidden=[n for n in static if 'vendor-three-' in n or 'vendor-motion' in n]
html=size('index.html'); shell=sum(size(p) for p in static)
def tally(files):
 def summed(fn):return sum(value for key,value in files.items() if fn(key))
 return dict(indexHtml=html,shellJS=shell,externalCSS=summed(lambda p:p.endswith('.css')),
  poster=summed(lambda p:p.startswith('v18/poster/')),fonts=summed(lambda p:p.endswith('.woff2')),
  threeAndMeshopt=summed(lambda p:any(x in p for x in ('vendor-three-core','vendor-three-webgl','meshopt-decoder','three.module-'))),
  provisionalStudy=summed(lambda p:p.startswith(('v18/study/','v17/plates/','v17/desk-v17.','v17/layers-v17.'))),
  motion=summed(lambda p:'vendor-motion' in p),total=html+sum(files.values()))
budgets={}; samples=[]
for profile,group in raw['g1'].items():
 runs=[]
 for idx,run in enumerate(group['runs']):
  files={urlsplit(r['name']).path.lstrip('/'):r['encodedBodySize'] for r in run['resources']}
  for k in files:
   if not files[k]:files[k]=size(k)
  budget=tally(files)
  actual=next(row['payloadBytes'] for row in wire if row['profile']==profile and row['sample']==idx+1)
  budget['total']+=actual-budget['fonts']
  budget['fonts']=actual
  if profile=='NET-M':
   members={k:v for k,v in files.items() if k.startswith(('v18/study/','v17/plates/'))}
   assert len(members) in (0,4) and all('-wide.webp' not in name for name in members), members
   assert sum(members.values())==budget['provisionalStudy']
   samples.append(dict(sample=idx+1,members=members,bytes=sum(members.values())))
  runs.append(budget)
 limits=base['firstScreenBytes'][profile]['limits']
 maxes={k:max(row[k] for row in runs) for k in limits}
 budgets[profile]=dict(max=maxes,limits=limits,runs=runs,failures=[k for k,v in maxes.items() if v>limits[k]])
periods=list(base['studyBytesByPeriod'])
byperiod={period:{fit:sum(size(p) for p in ['v18/study/views.json','v18/study/desk.glb',f'v18/study/book-{period}-{fit}.webp',f'v17/plates/plate-{period}-{fit}.webp']) for fit in ('wide','narrow')} for period in periods}
old=read(out.parent/'19.3a/g1.json')['g1']['NET-M']['runs']
assert all(tally({urlsplit(r['name']).path.lstrip('/'):r['encodedBodySize'] for r in run['resources']})['provisionalStudy']==793633 for run in old)
assert all(sample['bytes']==0 or sample['bytes'] in {sizes['narrow'] for sizes in byperiod.values()} for sample in samples)
g1={k:v['summary'] for k,v in raw['g1'].items()}
fail={k:[m for m,r in p.items() if r['limit'] is not None and (r['median'] is None or r['median']>r['limit'])] for k,p in g1.items()}
build=read(out/'build.json')
save(out/'formal/bytes-final.json',dict(round=build['round'],distSha256=build['distSha256'],profiles=budgets,mobileSamples=samples,studyBytesByPeriod=byperiod,
   byteAccountingControl={'originalFiveNightSamples':793633,'oldExceededLimit':True,'source':'../19.3a/g1.json'}))
save(cache/'g1-final-summary.json',{'g1Profiles':g1,'g1Failures':fail,'firstScreenBytes':budgets,'studyBytesByPeriod':byperiod,
 'manifest':dict(staticChunks=static,forbidden=forbidden,verdict='FAIL' if forbidden else 'PASS'),
 'G1':'FAIL' if any(fail.values()) or any(x['failures'] for x in budgets.values()) or forbidden else 'PASS'})
print({k:(v['max'],v['failures']) for k,v in budgets.items()})








