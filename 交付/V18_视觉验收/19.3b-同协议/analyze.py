from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlsplit
from collections import Counter
from hashlib import sha256
import json,sys,statistics
root=Path.cwd()
out=root/'交付/V18_视觉验收/19.3b-同协议'
sys.path.insert(0,str(root/'tools'))
import v18_perf_gate as g
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
base=read(out.parent/'19.3a/metrics.json')['firstScreenBytes']
raw=read(out/'raw.json');fonts=read(out/'fonts.json');builds=read(out/'builds.json')
cal=read(out/'calibration.json');meta=read(out/'protocol.json')
assert len(raw)==len(fonts)==30 and [r['sequence'] for r in raw]==list(range(1,31))
assert all((r['profile'],r['sample'],r['revision'])==tuple(k) for r,k in zip(raw,meta['order']))
rounds={};allchecks={}
for rev,b in builds.items():
 url=b['url']
 def size(k):
  with urlopen(Request(url+k,method='HEAD',headers={'Accept-Encoding':'br'})) as f:return int(f.headers['Content-Length'])
 manifest=json.load(urlopen(url+'.vite/manifest.json'));seen=set()
 def visit(k):
  if k in seen:return
  seen.add(k)
  for c in manifest[k].get('imports',[]):visit(c)
 visit('index.html');static=[manifest[k]['file'] for k in seen];html=size('index.html');shell=sum(map(size,static))
 byprofile={};checks={'manifest':not any('vendor-three-' in x or 'vendor-motion' in x for x in static)}
 for name in g.PROFILES:
  selected=[r for r in raw if r['profile']==name and r['revision']==rev]
  assert len(selected)==5
  summ=g.summarize([r['metrics'] for r in selected],name);rows=[]
  for run in selected:
   x=run['metrics'];w=fonts[run['sequence']-1]
   assert w['sequence']==run['sequence'] and w['revision']==rev
   fs={urlsplit(x['name']).path.lstrip('/'):x['encodedBodySize'] for x in x['resources']}
   for path in fs:
    if not fs[path]:fs[path]=size(path)
   def add(pred):return sum(v for k,v in fs.items() if pred(k))
   ft=w['payloadBytes']
   bts=dict(indexHtml=html,shellJS=shell,externalCSS=add(lambda k:k.endswith('.css')),poster=add(lambda k:k.startswith('v18/poster/')),fonts=ft,threeAndMeshopt=add(lambda k:any(token in k for token in ['vendor-three-core','vendor-three-webgl','meshopt-decoder','three.module-'])),provisionalStudy=add(lambda k:k.startswith(('v18/study/','v17/plates/','v17/desk-v17.','v17/layers-v17.'))),motion=add(lambda k:'vendor-motion' in k),total=html+sum(fs.values())-add(lambda k:k.endswith('.woff2'))+ft)
   rows.append(dict(sequence=run['sequence'],bytes=bts,fontRequests=len(w['requests']),duplicateURLs=w['duplicates'],fontBytesVerified=w['responseContentLengthMatches'] and w['resourceTimingMatches'],canvasFirstMarkedMs=x.get('canvasFirstMarkedMs')))
  limits=base[name]['limits'];gates={k:s['limit'] is None or s['median'] is not None and s['median']<=s['limit'] for k,s in summ.items()}
  gates.update(bytesAll=all(r['bytes'][k]<=limit for r in rows for k,limit in limits.items()),fontsAll=all(r['fontBytesVerified'] and not r['duplicateURLs'] and r['bytes']['fonts']<=60000 for r in rows),fcpAllRecorded=all(r['metrics'].get('vitals',{}).get('name')=='FCP' for r in selected))
  if name=='NET-A':gates['five3D']=all(r['metrics']['firstFrameMs'] is not None and r['metrics'].get('canvasFirstMarkedMs') is not None for r in selected)
  if name=='NET-M':gates['longTasksEach']=all(r['metrics']['longTasks']<=4 for r in selected)
  byprofile[name]=dict(summary=summ,limitsBytes=limits,runs=rows,checks=gates)
  checks.update({name+' '+k:v for k,v in gates.items()})
 rounds[rev]=dict(profiles=byprofile,checks=checks,failures=[k for k,v in checks.items() if not v]);allchecks[rev]=all(checks.values())
old=read(out.parent/'19.3b-r3/metrics.json')
m=dict(stage='19.3b',run='run_60155375a8bc',headBefore='f7a760bdb728b1ec6a86af76afac91b7d585e867',builds=builds,process=meta['meta'],samples=len(raw),records='raw.json',fonts='fonts.json',calibration=cal,buildChecks=allchecks,results=rounds,status='PASS' if all(allchecks.values()) and cal['fcpPass'] else 'FAIL',equivalentR3Evidence={k:old[k] for k in ('G2','G3','G4','protected160','protectedSha','routeCounts','tests','packTests','contrastMin','minTouchPx','overflowX')},cost='¥0',publication=False)
save(out/'metrics.json',m)
print(m['status'],{k:v['failures'] for k,v in rounds.items()})

