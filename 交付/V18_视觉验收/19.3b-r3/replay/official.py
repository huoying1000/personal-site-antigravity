"""Passive CDP listener on the official sampler's existing session. No additional page script or CDP commands."""
import sys,json
from pathlib import Path
from collections import Counter
from playwright.async_api import CDPSession
from record import Wire,save
sys.path.insert(0,str(Path('tools').resolve()))
import v18_perf_gate as gate
out=Path('交付/V18_视觉验收/19.3b-r3')
original_send=CDPSession.send
original_sample=gate.sample
wires=[]
async def send(self,method,params=None):
 if method=='Network.enable':wires.append(Wire(self))
 return await original_send(self,method,params)
async def sample(browser,url,profile,**kwargs):
 before=len(wires)
 raw=await original_sample(browser,url,profile,**kwargs)
 assert len(wires)==before+1
 requests=[r for r in wires[-1].report() if r['type']=='Font' or '.woff2' in r['url']]
 urls=Counter(r['url'] for r in requests)
 rt=[r for r in raw['resources'] if '.woff2' in r['name']]
 amounts=[(r['url'],r['dataBytes']) for r in requests]
 timings=[(r['name'],r['encodedBodySize']) for r in rt]
 sample=dict(profile=profile,sample=1+len([x for x in results if x['profile']==profile]),payloadBytes=sum(r['dataBytes'] for r in requests),wireBytesWithHeaders=sum(r.get('wireBytesWithHeaders',0) for r in requests),duplicates={k:v for k,v in urls.items() if v>1},crossCheck=sorted(amounts)==sorted(timings),complete=all(r.get('status')==200 and r.get('wireBytesWithHeaders',0)>0 and r['dataBytes']==int(r['length']) for r in requests),requests=requests)
 results.append(sample)
 return raw
results=[]
CDPSession.send=send;gate.sample=sample
try:code=gate.main()
finally:save(out/'font-requests.json',results)
assert len(results)==15 and all(r['complete'] and r['crossCheck'] for r in results)
print([(r['profile'],r['sample'],len(r['requests']),r['payloadBytes']) for r in results])
raise SystemExit(code)

