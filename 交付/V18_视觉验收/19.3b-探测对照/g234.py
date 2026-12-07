from pathlib import Path
from types import SimpleNamespace
import sys,asyncio
out=Path('交付/V18_视觉验收/19.3b-探测对照').resolve()
prev=out.parent/'19.3b-同协议/protocol.py';ns={};exec(compile(prev.read_text('utf8').split('asyncio.run(main())')[0],str(prev),'exec'),ns)
gate=ns['gate']
from v18_calibration import g34
g34.OUT=out
async def main():
 async with ns['async_playwright']() as p:
  for label in ['g2','g34']:
   b=await p.chromium.launch(executable_path=p.chromium.executable_path,args=[x for x in ns['args'] if x not in ['--use-angle=swiftshader','--enable-unsafe-swiftshader']]+['--enable-gpu'])
   try:
    if label=='g2':r=await gate.measure_g2(b,SimpleNamespace(stage='19.3b-r4',url='http://127.0.0.1:4491/'))
    else:r=await g34.measure(b,'http://127.0.0.1:4491/')
    ns['save'](out/(label+'.json'),r);print(label,{k:v['verdict'] for k,v in r['calibration'].items()},flush=True)
   finally:await b.close()
asyncio.run(main())

