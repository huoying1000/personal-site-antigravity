from pathlib import Path
import asyncio,sys,json,gzip
from hashlib import sha256
from urllib.request import urlopen
from collections import Counter
from playwright.async_api import async_playwright
from record import Wire,save
out=Path('交付/V18_视觉验收/19.3b-r3')
async def check(p,stage,port,w,h):
 dest=out/('diagnosis' if stage=='r2' else 'controls')
 url=f'http://127.0.0.1:{port}/'
 expected=json.loads(((out/'diagnosis' if stage=='r2' else out)/'build.json').read_text('utf8'))
 assert sha256(urlopen(url).read()).hexdigest()==expected['indexSha256']
 b=await p.chromium.launch(channel='msedge',args=['--disable-breakpad','--disable-crash-reporter','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 try:
  pg=await b.new_page(viewport={'width':w,'height':h}); c=await pg.context.new_cdp_session(pg)
  wire=Wire(c);await c.send('Network.enable');await c.send('Network.setCacheDisabled',{'cacheDisabled':True})
  ev=[];done=asyncio.Event();bc=await b.new_browser_cdp_session()
  if w==1440:
   bc.on('Tracing.dataCollected',lambda x:ev.extend(x['value']));bc.on('Tracing.tracingComplete',lambda _:done.set())
   await bc.send('Tracing.start',{'categories':'loading,blink.user_timing,devtools.timeline,toplevel','options':'record-until-full'})
  await pg.goto(url+'?v18=1&grade=read&debug=1')
  await pg.locator('.realm-reader[data-read=true]').wait_for()
  await pg.wait_for_function("performance.now()>=6100")
  await pg.evaluate('document.fonts.ready')
  await c.send('DOM.enable');await c.send('CSS.enable')
  root=(await c.send('DOM.getDocument'))['root']['nodeId']
  nodes={}
  for sel in ['.realm-reader h2','.realm-reader p a','.realm-reader p:nth-of-type(2)','.realm-menu h1','.realm-colophon','.realm-menu nav button']:
   n=(await c.send('DOM.querySelector',{'nodeId':root,'selector':sel}))['nodeId']
   if n:nodes[sel]=(await c.send('CSS.getPlatformFontsForNode',{'nodeId':n}))['fonts']
  state=await pg.evaluate("""() => ({tier:__v18Debug.realmHost().tier,state:__v18Debug.realmHost().state,
   reader:document.querySelector('.realm-reader').innerText,full:!!document.querySelector('link[href$="/F1-400.css"]'),
   overflow:document.documentElement.scrollWidth-innerWidth})""")
  raw=wire.report();fonts=[r for r in raw if r['type']=='Font'];urls=Counter(r['url'] for r in fonts)
  total=sum(r['dataBytes'] for r in fonts)
  row=dict(build=expected['distSha256'],viewport=[w,h],state=state,actualPaintedFonts=nodes,requests=raw,
   payloadBytes=total,duplicates={k:v for k,v in urls.items() if v>1},fontFiles=len(fonts))
  save(dest/f'{stage}-paper-{w}.json',row)
  if stage=='r3':
   assert len(fonts)==4 and total<=60000 and len(urls)==4 and not state['full'] and state['overflow']==0,row['state']
   assert any(f['isCustomFont'] for f in nodes['.realm-reader p a'])
  if w==1440:
   await bc.send('Tracing.end');await done.wait()
   with gzip.open(dest/f'{stage}-forced-read.trace.json.gz','wt',encoding='utf8') as f:json.dump({'traceEvents':ev},f,separators=(',',':'))
  print(stage,w,total,len(fonts),state,flush=True)
 finally:await b.close()
async def main():
 async with async_playwright() as p:
  for stage,port,w,h in [('r2',4490,1440,900),('r3',4491,1440,900),('r3',4491,390,844),('r3',4491,360,780)]:await check(p,stage,port,w,h)
asyncio.run(main())

