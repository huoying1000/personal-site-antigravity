import asyncio,json,sys
from pathlib import Path
from types import SimpleNamespace
from playwright.async_api import async_playwright
root=Path.cwd();out=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'tools'))
from v18_perf_gate import measure_g2
from v18_calibration import g34
g34.OUT=out
def save(n,v):(out/n).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n','utf8')
url='http://127.0.0.1:4495/'
async def main():
 async with async_playwright() as p:
  flags=['--disable-breakpad','--disable-crash-reporter','--disable-background-networking','--disable-component-update','--enable-gpu']
  b=await p.chromium.launch(executable_path=p.chromium.executable_path,args=flags)
  try:
   cdp=await b.new_browser_cdp_session()
   system=await cdp.send('SystemInfo.getInfo');version=await cdp.send('Browser.getVersion')
   pg=await b.new_page();await pg.goto('about:blank')
   renderer=await pg.evaluate("""()=>{const gl=document.createElement('canvas').getContext('webgl2',{powerPreference:'high-performance'});const e=gl.getExtension('WEBGL_debug_renderer_info');return gl.getParameter(e.UNMASKED_RENDERER_WEBGL)}""")
   await pg.close();save('gpu.json',dict(renderer=renderer,gpu=system['gpu'],version=version,flags=flags,executable=p.chromium.executable_path))
   assert 'NVIDIA' in renderer and 'SwiftShader' not in renderer
   g2=await measure_g2(b,SimpleNamespace(url=url,stage='19.3b'));save('g2.json',g2);print('G2',g2['calibration'],flush=True)
   if g2['calibration']['G2']['verdict']!='PASS':return
   values=await g34.measure(b,url);save('g34.json',values);print('G3/G4',values['calibration'],flush=True)
  finally:await b.close()
asyncio.run(main())
