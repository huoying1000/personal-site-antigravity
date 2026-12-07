"""Passive CDP listener on the official sampler's existing session. No additional page script or CDP commands."""
import sys,json
from pathlib import Path
from collections import Counter
from playwright.async_api import CDPSession
from record import Wire,save
sys.path.insert(0,str(Path('tools').resolve()))
import v18_perf_gate as gate
out=Path('交付/V18_视觉验收/19.3b-r3/formal')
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

import asyncio,os
from playwright.async_api import async_playwright
async def main():
 batches={}
 async with async_playwright() as pw:
  for name in gate.PROFILES:
   raw=[]
   for i in range(gate.SAMPLES):
    b=await pw.chromium.launch(channel='msedge',args=['--disable-breakpad','--disable-crash-reporter','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    try:
     version=b.version
     bc=await b.new_browser_cdp_session()
     info=await bc.send('SystemInfo.getProcessInfo')
     pid=next(r['id'] for r in info['processInfo'] if r['type']=='browser')
     await bc.detach()
     raw.append(await sample(b,'http://127.0.0.1:4491/?v18=1',name,v17=False))
     results[-1]['browserPID']=pid
     print(name,i+1,pid,raw[-1]['fcpMs'],raw[-1]['firstFrameMs'],raw[-1]['longTasks'],results[-1]['payloadBytes'],flush=True)
    finally:
     await b.close()
    save(out/'font-requests.json',results)
   batches[name]={'summary':gate.summarize(raw,name),'runs':raw}
   save(out/'g1-final.json',dict(browserVersion=version,profiles=gate.PROFILES,firstScreenObservationMs=gate.WINDOW_MS,stage='19.3b-r3',g1=batches))
 assert len(results)==15 and len({r['browserPID'] for r in results})==15
asyncio.run(main())
