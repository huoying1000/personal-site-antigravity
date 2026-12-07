import sys,asyncio,json
from pathlib import Path
from PIL import Image,ImageStat,ImageChops
from playwright.async_api import async_playwright
from types import SimpleNamespace
from hashlib import sha256
sys.path.insert(0,str(Path('tools').resolve()))
import v18_poster_sheet as sheet
o=Path('交付/V18_视觉验收/19.3b-r3')
new=o
comparison=Path('交付/V18_接力/19.3b_对照/r3')
new.mkdir(exist_ok=True);comparison.mkdir(parents=True,exist_ok=True)
checks=[]
async def photograph(page):
 info=await page.locator('[data-v18-poster]').evaluate("""async el=>{await el.decode();await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));return {src:new URL(el.currentSrc).pathname.slice(1),opacity:getComputedStyle(el).opacity,w:innerWidth,h:innerHeight}}""")
 w,h=info['w'],info['h']
 assert info['opacity']=='1',info
 src=Image.open(Path('site/dist')/info['src']).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
 rect=(int(w*.3),int(h*.65),int(w*.9),int(h*.95))
 for i in range(15):
  im=sheet.decode(await page.screenshot())
  diff=ImageStat.Stat(ImageChops.difference(im.crop(rect),src.crop(rect))).mean
  checks.append({'asset':info['src'],'capture':i+1,'meanAbsoluteRGB':diff})
  if max(diff)<4: return im
  await page.wait_for_timeout(80)
 raise ValueError((info,checks[-1]))
s=Path('tools/v18_poster_sheet.py').read_text('utf8')
start=s.index('async def screenshot_posters(');end=s.index('async def capture_handoff(',start)
code=s[start:end].replace('decode(await page.screenshot())','await photograph(page)')
code=code.replace('            await page.add_style_tag(url="/fonts/F1-400.css")', '')
assert code.count('await photograph(page)')==2
scope={**vars(sheet),'photograph':photograph}
exec(compile(code,'validated-poster-capture','exec'),scope)
def keep_frames(name, times):
 import base64
 folder=comparison/'frames'/name
 folder.mkdir(parents=True,exist_ok=True)
 rows=[]
 for i,(at,data) in enumerate(times):
  fname=f'{i:04}.jpg'
  payload=base64.b64decode(data)
  (folder/fname).write_bytes(payload)
  rows.append(dict(file=fname,msRelativeToTransitionStart=at,sha256=sha256(payload).hexdigest()))
 (folder/'index.json').write_text(json.dumps(rows,indent=2)+'\n','utf8')

handoff=s[end:s.index('def contrast_calibration(',end)]
line='        ticks = list(range(-40, 481, 40))'
assert handoff.count(line)==1
handoff=handoff.replace(line,'        keep_frames(name,times)\n'+line)
scope['keep_frames']=keep_frames
exec(compile(handoff,'original-screencast-with-frame-archive','exec'),scope)
args=SimpleNamespace(url='http://127.0.0.1:4491/?v18=1',prototype=Path('C:/Users/lanyangyang/Desktop/V18_资料/原型/卷二/R1_首屏与切境.html'),out=new,comparisons=comparison)
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='msedge',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-breakpad','--disable-crash-reporter'])
  try:
   rows=await scope['screenshot_posters'](b,args)
   await scope['capture_handoff'](b,args)
   (new/'poster-contrast-calibration.json').write_text(json.dumps(sheet.contrast_calibration(),indent=2),'utf8')
  finally:
   (new/'paint-checks.json').write_text(json.dumps(checks,indent=2),'utf8')
   await b.close()
 (new/'poster-contrast.json').write_text(json.dumps(rows,indent=2),'utf8')
 print('actual poster crops verified',len(rows),len(list(comparison.glob('*.webp'))),max(max(r['meanAbsoluteRGB']) for r in checks))
asyncio.run(main())


