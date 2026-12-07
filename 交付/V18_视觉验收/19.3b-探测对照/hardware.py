from pathlib import Path
import sys,asyncio,inspect,json,os
from statistics import median
from collections import Counter
root=Path.cwd(); out=root/'交付/V18_视觉验收/19.3b-探测对照';prev=root/'交付/V18_视觉验收/19.3b-同协议/protocol.py'
ns={'__name__':'existing_proto'};exec(compile(prev.read_text('utf8').split('asyncio.run(main())')[0],str(prev),'exec'),ns)
gate=ns['gate'];save=ns['save'];now=ns['now']
hook="""() => {
 let gl=null, info=null, gotAt=null, opened=null, extAt=null, calls=0;
 const ctx=HTMLCanvasElement.prototype.getContext;
 const ext=WebGL2RenderingContext.prototype.getExtension;
 HTMLCanvasElement.prototype.getContext=function(k,attrs,...rest){
  if(gl || k!=='webgl2'||attrs?.powerPreference!=='high-performance')return ctx.apply(this,arguments);
  opened=performance.now();const r=ctx.apply(this,arguments);gotAt=performance.now();gl=r;calls++;return r;
 };
 function identify(how){
  if(!gl || info)return;
  const e=ext.call(gl,'WEBGL_debug_renderer_info');extAt=performance.now();
  info={when:how,sameProbeContext:true,extension:!!e,vendor:e&&gl.getParameter(e.UNMASKED_VENDOR_WEBGL),renderer:e&&gl.getParameter(e.UNMASKED_RENDERER_WEBGL)};
 }
 WebGL2RenderingContext.prototype.getExtension=function(k){
  if(this===gl && k==='WEBGL_lose_context')identify('after tier decision, before application releases probe context');
  return ext.apply(this,arguments);
 };
 window.__captureProbe=()=>{
  const h=window.__v18Debug?.realmHost?.();identify('after G1 observation');
  return {host:h,probeP50:h?.probe?.p50===Infinity?'Infinity':h?.probe?.p50??null,info,opened,gotAt,extAt,calls,
    observedAt:performance.now(),paper:!!document.querySelector('.realm-reader[data-read]'),
    resources:performance.getEntriesByType('resource').map(e=>({url:e.name,start:e.startTime,end:e.responseEnd,initiator:e.initiatorType})),
    paint:performance.getEntriesByType('paint').map(e=>({name:e.name,start:e.startTime}))};
 };
}"""
orig_init=gate.INIT
gate.INIT='(options)=>{('+hook+')();('+orig_init+')(options);}'
src=inspect.getsource(gate.sample);old='({...window.__g1,'
assert src.count(old)==1
exec(compile(src.replace(old,'({...window.__g1,diagnostic:window.__captureProbe(),'),'<existing sampler with read-only receipt>','exec'),gate.__dict__)
async def run(mode):
 folder=out/mode;folder.mkdir(exist_ok=True)
 software=mode=='software'
 flags=ns['args'] if software else [x for x in ns['args'] if x not in ['--use-angle=swiftshader','--enable-unsafe-swiftshader']]+['--enable-gpu']
 builds=json.loads((out/'builds.json').read_text('utf8'))
 order=[('NET-A',i,r) for i in range(1,6) for r in (('r3','19.3a') if i%2 else ('19.3a','r3'))] if software else [(p,i,'r3') for p in gate.PROFILES for i in range(1,6)]
 if mode=='hardware-identity': order=[('NET-A',1,'r3')]
 save(folder/'plan.json',dict(order=order,flags=flags,windowMs=gate.WINDOW_MS,limits=gate.LIMITS,cdp=gate.PROFILES,deadlineA=6000,missingAChargedMs=6000,firstFrame5Of5=True,observer='previous protocol; diagnostic debug=1; retain original sample wait and clock'))
 async with ns['async_playwright']() as pw:
  exe=pw.chromium.executable_path
  b=await pw.chromium.launch(executable_path=exe,args=flags)
  try:
   meta=await ns['session_meta'](b,exe);meta['flags']=flags
   ctx=await b.new_context(service_workers='block');pg=await ctx.new_page();await pg.goto('about:blank');await ctx.close()
   save(folder/'process.json',meta)
   results=[];fonts=[]
   for seq,(p,i,rev) in enumerate(order,1):
    assert not b.contexts
    url=builds[rev]['url']+'?v18=1&debug=1'
    start=now();original=await gate.sample(b,url,p);end=now()
    assert not b.contexts
    d=original['diagnostic'];w=[x for x in ns['ledger'][-1].report() if x['type']=='Font' or '.woff2' in x['url']]
    urls=Counter(x['url'] for x in w);rt=sorted((x['name'],x['encodedBodySize']) for x in original['resources'] if '.woff2' in x['name'])
    keys=dict(seq=seq,profile=p,num=i,revision=rev,pid=meta['pid'])
    fonts.append(dict(**keys,requests=w,payloadBytes=sum(x['dataBytes'] for x in w),duplicates={k:v for k,v in urls.items() if v>1},verified=bool(w) and all(x.get('status')==200 and x.get('wireBytesWithHeaders',0)>0 and not x.get('fromDiskCache') and x['dataBytes']==int(x['length']) for x in w) and rt==sorted((x['url'],x['dataBytes']) for x in w)))
    results.append(dict(**keys,start=start,end=end,raw=original,firstFrameForMedianMs=original['firstFrameMs'] if original['firstFrameMs'] is not None else 6000 if p=='NET-A' else None))
    save(folder/'raw.json',results);save(folder/'fonts.json',fonts)
    if seq==1:
     c=await b.new_browser_cdp_session()
     try:save(folder/'system-info.json',await c.send('SystemInfo.getInfo'))
     except Exception as exc:save(folder/'system-info.json',{'error':str(exc)})
     await c.detach()
    print(seq,rev,p,i,d['host']['tier'],d['probeP50'],d['host']['probe']['elapsedMs'],d['host']['state'],(d['info'] or {}).get('renderer'),original.get('canvasFirstMarkedMs'),original['firstFrameMs'],flush=True)
    if not software:
     txt=(d.get('info') or {}).get('renderer') or ''
     if not txt or any(k in txt.lower() for k in ['swiftshader','llvmpipe','warp','basic render','software']):break
  finally:await b.close()
asyncio.run(run(sys.argv[1]))

