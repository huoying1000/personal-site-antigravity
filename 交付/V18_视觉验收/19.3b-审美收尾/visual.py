from pathlib import Path
import asyncio,json,sys,base64,hashlib,io
from bisect import bisect_right
from types import SimpleNamespace
from PIL import Image,ImageDraw
from playwright.async_api import async_playwright
root=Path.cwd();out=root/'交付/V18_视觉验收/19.3b-审美收尾'
pairs=root/'交付/V18_接力/19.3b_对照/审美收尾'
pairs.mkdir(parents=True,exist_ok=True)
def save(k,v):k.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n','utf8')
sys.path.insert(0,str(root/'tools'))
import v18_poster_sheet as sheet
from hashlib import sha256
args=SimpleNamespace(url='http://127.0.0.1:4495/?v18=1',prototype=Path('C:/Users/lanyangyang/Desktop/V18_资料/原型/卷二/R1_首屏与切境.html'),out=out,comparisons=pairs)
# Use the previous validated compositor screenshot crop and matching R1 page.
original=(out.parent/'19.3b-r3/replay/visuals.py').read_text('utf8')
source=original[original.index('checks=[]'):original.index('def keep_frames')]
from PIL import ImageChops,ImageStat
source=source.replace('scope={', "code=code.replace('first-screen-sheet.webp','poster-only-grid.webp')\nscope={")
exec(source,globals())
init="""(() => {
window.film={samples:[],events:[],start:null};
const film=window.film;
const record=(type,e)=>{if(e.propertyName==='opacity' && e.target.matches('.realm-poster,.realm-stage canvas'))
 film.events.push({type,element:e.target.tagName,at:performance.now(),duration:Math.round(1000*e.elapsedTime)});};
for(const type of ['transitionstart','transitionend'])document.addEventListener(type,e=>record(type,e));
const observer=new MutationObserver(()=>{
 const canvas=document.querySelector('.realm-stage canvas[data-v18-first-frame]');
 if(!canvas || film.start!==null)return;
 film.start=performance.now();
 const img=document.querySelector('.realm-poster'), stage=canvas.parentElement;
 function read(){
 const texts=[...document.querySelectorAll('.realm-titles,.realm-menu nav,.realm-titles h1,.realm-colophon,.realm-subtitle,.realm-menu button')].map(el=>{
 const r=el.getBoundingClientRect(),s=getComputedStyle(el);
 return [r.x,r.y,r.width,r.height,s.opacity,s.visibility,s.color]});
 film.samples.push({time:performance.now()-film.start,poster:+getComputedStyle(img).opacity,canvas:+getComputedStyle(canvas).opacity,
 paper:getComputedStyle(stage).backgroundColor,texts});
 if(performance.now()-film.start<540)requestAnimationFrame(read);else film.done=true;
 }
 read();observer.disconnect();
});observer.observe(document,{subtree:true,attributes:true,attributeFilter:['data-v18-first-frame']});
})();"""
async def transition(browser,key,view,reduced):
    ctx=await browser.new_context(viewport=dict(zip(('width','height'),view)),reduced_motion='reduce' if reduced else 'no-preference',service_workers='block')
    label='night' if key=='390' else 'afternoon'
    await ctx.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{label}')")
    await ctx.add_init_script(init)
    pg=await ctx.new_page();cdp=await ctx.new_cdp_session(pg);shots=[]
    async def frame(ev):
        shots.append((ev['metadata']['timestamp']*1000,ev['data']))
        await cdp.send('Page.screencastFrameAck',{'sessionId':ev['sessionId']})
    if not reduced:
        cdp.on('Page.screencastFrame',frame)
        await cdp.send('Page.startScreencast',{'format':'jpeg','quality':88,'maxWidth':view[0],'maxHeight':view[1],'everyNthFrame':1})
    await pg.goto(args.url+'&grade=lite')
    await pg.wait_for_function('window.film?.done',timeout=15000)
    data=await pg.evaluate('({...film,epoch:performance.timeOrigin})')
    if not reduced:
        await cdp.send('Page.stopScreencast')
        frames=sorted((at-data['epoch']-data['start'],raw) for at,raw in shots)
        folder=pairs/'frames'/key;folder.mkdir(parents=True,exist_ok=True)
        idx=[]
        for i,(at,b64) in enumerate(frames):
            payload=base64.b64decode(b64);name=f'{i:04}.jpg';(folder/name).write_bytes(payload)
            idx.append(dict(file=name,msFromReveal=at,sha256=sha256(payload).hexdigest()))
        save(folder/'index.json',idx)
        ticks=list(range(-40,481,40));tileW=350 if key=='1440' else 185;tileH=round(tileW*view[1]/view[0]);cols=3 if key=='1440' else 5
        strip=Image.new('RGB',(cols*(tileW+12)+12,((len(ticks)+cols-1)//cols)*(tileH+37)+12),'#18191c');draw=ImageDraw.Draw(strip)
        for i,t in enumerate(ticks):
            ix=max(0,bisect_right([s[0] for s in frames],t)-1);im=Image.open(folder/idx[ix]['file']).convert('RGB')
            x=12+i%cols*(tileW+12);y=12+i//cols*(tileH+37)
            strip.paste(im.resize((tileW,tileH),Image.Resampling.LANCZOS),(x,y+25))
            draw.text((x,y),f"{t:+} ms / frame {ix}",fill='white',font=sheet.label_font())
        strip.save(pairs/f'{key}-poster-to-3d-40ms.webp',quality=93)
    rows=data['samples'];ends=[(r['element'],r['duration']) for r in data['events'] if r['type']=='transitionend']
    data['checks']=dict(fixedText=all(r['texts']==rows[0]['texts'] for r in rows),exclusive=all(r['poster']*r['canvas']==0 for r in rows),end=rows[-1]['canvas']==1 and rows[-1]['poster']==0,durations=not ends if reduced else ends==[('IMG',160),('CANVAS',240)])
    await ctx.close();return data
async def live(browser):
    values={}
    for name,(w,h) in sheet.VIEWPORTS.items():
        for period in sheet.PERIODS:
            ctx=await browser.new_context(viewport={'width':w,'height':h},service_workers='block')
            await ctx.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{period}')")
            page=await ctx.new_page();await page.goto(args.url+'&grade=lite')
            await page.wait_for_function("document.querySelector('html').dataset.period==='"+period+"' && document.querySelector('canvas[data-v18-first-frame]') && getComputedStyle(document.querySelector('.realm-stage canvas')).opacity==='1' && getComputedStyle(document.querySelector('.realm-poster')).visibility==='hidden'")
            await page.evaluate('document.fonts.ready')
            fields=await page.evaluate(sheet.METADATA,sheet.TEXT)
            sample=out/'3d';sample.mkdir(exist_ok=True);await page.screenshot(path=sample/f'{name}-{period}.png')
            await page.add_style_tag(content='.realm-titles, .realm-menu nav {visibility:hidden!important}')
            bg=sheet.decode(await page.screenshot())
            for r in fields:r['minimum']=round(sheet.min_contrast(bg,r),4)
            values[name+'-'+period]=dict(text=fields,minimum=min(r['minimum'] for r in fields))
            save(out/'3d-contrast.json',values);await ctx.close()
    return values
async def main():
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path=p.chromium.executable_path,args=['--enable-gpu','--disable-background-networking','--disable-component-update','--disable-breakpad','--disable-crash-reporter'])
        try:
            posters=await scope['screenshot_posters'](browser,args);save(out/'poster-contrast.json',posters)
            exec(compile((out/'overview.py').read_text('utf8'), 'nine pairs overview', 'exec'),{})
            save(out/'contrast-calibration.json',sheet.contrast_calibration());save(out/'paint-checks.json',checks)
            # Preserve the whole two-viewport transition batch before evaluating it.
            trans={}
            for key,view in sheet.VIEWPORTS.items():
                for reduce in (False,True):
                    trans[f'{key}-{"reduced" if reduce else "normal"}']=await transition(browser,key,view,reduce)
                    save(out/'transition.json',trans)
            rows=await live(browser)
            result=dict(posterMin=min(r['contrastMin'] for r in posters.values()),liveMin=min(r['minimum'] for r in rows.values()),transition=all(all(q['checks'].values()) for q in trans.values()),calibration=sheet.contrast_calibration()['verdict'])
            save(out/'visual-score.json',result)
        finally:await browser.close()
asyncio.run(main())

