import asyncio,sys,json,os
from pathlib import Path
from playwright.async_api import async_playwright
from record import Wire,save
sys.path.insert(0,str(Path('tools').resolve()))
import v18_perf_gate as gate
out=Path('交付/V18_视觉验收/19.3b-r3/diagnosis')
monitor="""(() => {
 const events=window.r3events=[]; let reads=0;
 const add=(name,extra={})=>events.push({name,at:performance.now(),...extra});
 const hook=(object,key,label,guard=()=>true)=>{const orig=object[key];object[key]=function(...a){if(!guard(...a))return orig.apply(this,a);const t=performance.now();const res=orig.apply(this,a);add(label,{start:t,elapsed:performance.now()-t,result:typeof res==='boolean'?res:!!res});return res;};};
 hook(HTMLCanvasElement.prototype,'getContext','getContext(webgl2)',type=>type==='webgl2');
 hook(WebGL2RenderingContext.prototype,'readPixels','probeReadPixels',()=>++reads<=12);
 hook(WebGL2RenderingContext.prototype,'linkProgram','linkProgram',()=>reads===0);
 hook(WebGL2RenderingContext.prototype,'getProgramParameter','linkStatus',(_,p)=>reads===0 && p===35714);
 let prev;
 new MutationObserver(()=>{const h=window.__v18Debug?.realmHost?.();const state=[h?.state,h?.tier,!!document.querySelector('.realm-reader[data-read]'),!!document.querySelector('link[href$="/F1-400.css"]')];const key=JSON.stringify(state);if(key!==prev){prev=key;add('DOM',{state,probe:h?.probe,history:h?.events});}}).observe(document,{childList:true,subtree:true,attributes:true,attributeFilter:['data-interface','data-v18-first-frame']});
})()"""
async def run(p,label,option):
 b=await p.chromium.launch(channel='msedge',args=['--disable-breakpad','--disable-crash-reporter','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 c=await b.new_context(viewport=dict(width=1440,height=900),device_scale_factor=1,service_workers='block')
 await c.add_cookies([{'name':'r3test','value':'1','url':'http://127.0.0.1:4490'}])
 pg=await c.new_page(); cd=await c.new_cdp_session(pg); ledger=Wire(cd); await cd.send('Network.enable')
 await cd.send('Network.setCacheDisabled',{'cacheDisabled':True});await cd.send('Network.emulateNetworkConditions',{'offline':False,'latency':20,'downloadThroughput':2500000,'uploadThroughput':-1})
 await pg.add_init_script(monitor);await pg.add_init_script('('+gate.INIT+')({v17:false,windowMs:3000})')
 await pg.goto('http://127.0.0.1:4490/?v18=1&debug=1'+option,wait_until='commit')
 await pg.wait_for_function('performance.now()>=6100')
 d=await pg.evaluate("""() => ({g1:__g1,events:r3events,host:window.__v18Debug?.realmHost(),boot:[...document.querySelectorAll('link[rel=preload]')].map(e=>({href:e.href,as:e.as,crossorigin:e.getAttribute('crossorigin')})),faces:[...document.fonts].filter(f=>f.status==='loaded').map(f=>({family:f.family,range:f.unicodeRange})),resources:performance.getEntriesByType('resource').filter(r=>r.name.includes('/fonts/')).map(r=>({name:r.name,start:r.startTime,end:r.responseEnd,bytes:r.encodedBodySize,initiator:r.initiatorType}))})""")
 d['requests']=ledger.report();d['browser']=b.version
 save(out/(label+'.json'),d)
 print(label,d['host']['tier'],d['host'].get('probe'),d['g1']['firstFrameMs'],len(d['resources']),flush=True)
 await b.close()
async def main():
 async with async_playwright() as p:
  for i in range(6):await run(p,'auto-cold-'+str(i+1),'')
  await run(p,'forced-read-control','&grade=read')
asyncio.run(main())
