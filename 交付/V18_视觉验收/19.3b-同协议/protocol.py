import asyncio,json,sys,os
from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
from collections import Counter
from playwright.async_api import async_playwright,CDPSession
root=Path.cwd()
out=root/'交付/V18_视觉验收/19.3b-同协议'
job=Path(os.environ['TMPDIR'])/'19.3b-chromium'
sys.path[:0]=[str(root/'tools'),str(root/'交付/V18_视觉验收/19.3b-r3/replay')]
from record import Wire,save
import v18_perf_gate as gate
def now():return datetime.now(timezone.utc).isoformat()
args=['--disable-breakpad','--disable-crash-reporter','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking','--disable-component-update']
lib=job/'node_modules/web-vitals/dist/web-vitals.iife.js'
iife=lib.read_text('utf8')
old="observe('paint', e => { if (e.name === 'first-contentful-paint') result.fcpMs = e.startTime; });"
assert gate.INIT.count(old)==1
init=gate.INIT.replace(old,"webVitals.onFCP(m => { result.fcpMs=m.value; result.vitals={name:m.name,id:m.id,value:m.value,entries:m.entries.map(e=>({name:e.name,startTime:e.startTime})),rating:m.rating}; });")
line='const canvas = document.querySelector(selectors[2]);'
assert init.count(line)==1
init=init.replace(line,line+" if (canvas && result.canvasFirstMarkedMs == null) result.canvasFirstMarkedMs=now;")
gate.INIT='(options)=>{\n'+iife+'\n;('+init+')(options);}'
original_send=CDPSession.send
ledger=[]
async def send(self,method,params=None):
 if method=='Network.enable':ledger.append(Wire(self))
 return await original_send(self,method,params)
CDPSession.send=send
async def session_meta(browser,exe):
 c=await browser.new_browser_cdp_session()
 proc=(await c.send('SystemInfo.getProcessInfo'))['processInfo']
 pid=next(x['id'] for x in proc if x['type']=='browser')
 version=await c.send('Browser.getVersion');await c.detach()
 return dict(pid=pid,path=exe,browser=version,flags=args,webVitals=lib.as_posix(),webVitalsSHA256=sha256(lib.read_bytes()).hexdigest())
async def calibrate(p,exe):
 b=await p.chromium.launch(executable_path=exe,args=args)
 try:
  meta=await session_meta(b,exe)
  async def case(label,ms):
   c=await b.new_context(service_workers='block')
   try:
    page=await c.new_page()
    await page.add_init_script(iife+"\nwebVitals.onFCP(m=>window.calFCP={name:m.name,value:m.value,entry:m.entries[0].startTime});")
    url='http://127.0.0.1:4491/__measurement_only_fcp__'
    await page.route(url,lambda route:route.fulfill(status=200,content_type='text/html',body=f'<!doctype html><body><script>setTimeout(()=>document.body.append("FCP"),{ms})</script>'))
    await page.goto(url)
    await page.wait_for_function('window.calFCP')
    return await page.evaluate('window.calFCP')
   finally:await c.close()
  rows=[await case('preflight',10),await case('good',10),await case('good',10),await case('bad',900)]
  ok=all(x['value']<=200 for x in rows[1:3]) and rows[3]['value']>=900 and all(x['entry']==x['value'] for x in rows)
  save(out/'calibration.json',dict(browser=meta,preflight=rows[0],good=rows[1:3],injected900msDelay=rows[3],fcpPass=ok,originalCalibration='../19.3b-r3/calibration.json',scope='FCP reader verification, preflight excluded; separate browser, original observer/calibrated thresholds retained'))
  print('calibration',rows,ok,flush=True)
 finally:await b.close()
async def formal(p,exe):
 b=await p.chromium.launch(executable_path=exe,args=args)
 try:
  start=now();meta=await session_meta(b,exe)
  warm=await b.new_context(service_workers='block');pg=await warm.new_page();await pg.goto('about:blank');assert pg.url=='about:blank';await warm.close()
  order=[(name,i,rev) for name in gate.PROFILES for i in range(1,6) for rev in (('r2','r3') if (i+list(gate.PROFILES).index(name))%2 else ('r3','r2'))]
  save(out/'protocol.json',dict(start=start,meta=meta,order=order,warmup={'navigation':'about:blank','times':1,'counted':False},profiles=gate.PROFILES,limits=gate.LIMITS,windowMs=gate.WINDOW_MS,context='fresh and serial; service_workers=block; CDP cacheDisabled=true',perfGateSHA256=sha256((root/'tools/v18_perf_gate.py').read_bytes()).hexdigest(),tmp={k:os.environ[k] for k in ['TMP','TEMP','TMPDIR','PYTHONUTF8','PYTHONIOENCODING','PLAYWRIGHT_BROWSERS_PATH']}))
  raw=[];fonts=[]
  for seq,(profile,num,rev) in enumerate(order,1):
   assert not b.contexts
   url='http://127.0.0.1:'+('4490' if rev=='r2' else '4491')+'/?v18=1'
   before=len(ledger);t=now()
   result=await gate.sample(b,url,profile)
   end=now();assert len(ledger)==before+1 and not b.contexts
   allreq=ledger[-1].report();ff=[r for r in allreq if r['type']=='Font' or '.woff2' in r['url']]
   for r in ff:r['referrerPolicy']=r.pop('mode',None)
   urls=Counter(r['url'] for r in ff)
   rt=[(r['name'],r['encodedBodySize']) for r in result['resources'] if '.woff2' in r['name']]
   ok=bool(ff) and all(r.get('status')==200 and r.get('wireBytesWithHeaders',0)>0 and r['dataBytes']==int(r['length']) and not r['fromDiskCache'] for r in ff)
   keys=dict(sequence=seq,profile=profile,revision=rev,sample=num,pid=meta['pid'])
   raw.append(dict(**keys,start=t,end=end,contextClosed=True,metrics=result))
   fonts.append(dict(**keys,payloadBytes=sum(r['dataBytes'] for r in ff),wireBytesWithHeaders=sum(r.get('wireBytesWithHeaders',0) for r in ff),duplicates={u:n for u,n in urls.items() if n>1},responseContentLengthMatches=ok,resourceTimingMatches=sorted(rt)==sorted((r['url'],r['dataBytes']) for r in ff),requests=ff))
   save(out/'raw.json',raw);save(out/'fonts.json',fonts)
   print(seq,rev,profile,num,meta['pid'],result['fcpMs'],result.get('canvasFirstMarkedMs'),result['firstFrameMs'],result['longTasks'],fonts[-1]['payloadBytes'],flush=True)
  assert len(raw)==30
 finally:await b.close()
async def main():
 async with async_playwright() as p:
  exe=p.chromium.executable_path
  assert Path(exe).is_file() and Path(exe).is_relative_to(os.environ['PLAYWRIGHT_BROWSERS_PATH'])
  await calibrate(p,exe)
  await formal(p,exe)
asyncio.run(main())

