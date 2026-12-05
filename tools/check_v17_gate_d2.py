"""Reproduce Gate D-2 in the production build on local Edge."""
import argparse
import json
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import expect, sync_playwright

from check_v17_gate_c2 import ratio, text_contrast
from check_v17_gate_d import narrow
from check_v17_map_flight import after
from check_v17_pinboard import CLOCKS, EVENTS, fixed_time, settled
from check_v17_yarn import board
from site_audit import Audit, launch, local_url
from v17_visual_audit import contrast

DARK = ('predawn', 'dusk', 'night', 'late_night')
INK = '.map-folder-tab :is(strong,span),.map-reader :is(h4,h5,p,p strong,time,time span,button)'
CLOCK_OPTIONS = ['auto', *CLOCKS]


def load_board(audit, page, clock, alias='052', base=None):
    # The shared helper reads audit.url. Temporarily use the frozen Gate D entry.
    if base is None:
        return board(audit, page, alias, clock)
    fixed_time(page,CLOCKS[clock])
    audit.goto(page,'map/person/'+alias,base=base)
    return settled(page,True)


def open_folder(page, alias):
    page.locator('[data-tie-id]').nth(1).click()
    heading=page.locator('.map-reader h4')
    expect(heading).to_have_text(EVENTS[alias])
    expect(heading).to_be_focused()
    after(page,31 if page.viewport_size['width']>=500 else 38)
    return page.locator('.map-reader')


def capture(audit, base, alias, width, clock, state, raw):
    with audit.page(width,base=base) as page:
        canvas=load_board(audit,page,clock,alias,base)
        page.locator('.spaces-overlay').evaluate('e=>e.scrollTop=0')
        if state!='overview':
            folder=open_folder(page,alias)
        if state=='folder':
            folder.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
        elif state=='flight':
            canvas.scroll_into_view_if_needed()
        page.screenshot(path=raw.with_stem(raw.stem+'-full'),scale='css',animations='disabled')
        canvas.screenshot(path=raw.with_stem(raw.stem+'-canvas'),scale='device')
        if state=='folder':
            folder.screenshot(path=raw,scale='css',animations='disabled')
        return canvas.evaluate("""c=>({
          eye:c.dataset.mapCamera, target:c.dataset.mapLookAt, fov:+c.dataset.mapFov,
          angle:+c.dataset.mapAngle, clock:c.dataset.lightTime,
          viewport:[innerWidth,innerHeight,devicePixelRatio],stage:[c.clientWidth,c.clientHeight]
        })""")


def plates(items, output, columns=2, tile=(830,540)):
    w,h=tile
    rows=(len(items)+columns-1)//columns
    sheet=Image.new('RGB',(columns*(w+20)+12,rows*(h+46)+12),'#241b16')
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('msyh.ttc',18)
    for i,(file,label) in enumerate(items):
        frame=Image.open(file).convert('RGB')
        frame.thumbnail(tile,Image.Resampling.LANCZOS)
        x,y=i%columns*(w+20)+16,i//columns*(h+46)+12
        draw.text((x,y),label,font=font,fill='#f5ecde')
        sheet.paste(frame,(x+(w-frame.width)//2,y+31))
    sheet.save(output,optimize=True)


def seven_clocks(audit,out,raw):
    rows={}; images=[]
    for clock,time in CLOCKS.items():
        audit.current='clock-'+clock
        with audit.page(1440) as page:
            canvas=load_board(audit,page,clock)
            path=raw/('clock-'+clock+'.png')
            page.screenshot(path=path,scale='css',animations='disabled')
            canvas_path=raw/('clock-'+clock+'-canvas.png')
            frame=Image.open(BytesIO(canvas.screenshot(path=canvas_path))).convert('RGB')
            state=canvas.evaluate("""c=>({clock:c.dataset.lightTime,heightVh:100*c.clientHeight/innerHeight,
              eye:c.dataset.mapCamera,target:c.dataset.mapLookAt,fov:+c.dataset.mapFov,
              buffer:[c.width,c.height], rig:JSON.parse(c.dataset.lightApplied)})""")
            assert state['clock']==time and state['heightVh']>=64,state
            state['contrast']=contrast(frame)
            rows[clock]=state
            images.append((path,time))
    for clock in ('night','late_night'):
        assert 6<=rows[clock]['contrast']['ratio']<=16,rows[clock]
    plates(images,out/'00_map_seven_clocks.png',columns=4,tile=(490,308))
    return rows


def audit_controls(audit,width,clock,raw):
    with audit.page(width) as page:
        canvas=load_board(audit,page,clock,'005')
        page.locator('.spaces-overlay').evaluate('e=>e.scrollTop=0')
        header=page.locator('.spaces-head')
        trigger=header.get_by_role('button',name='光照',exact=True)
        options=header.get_by_role('radio')
        if width<500:
            trigger.focus()
            assert trigger.evaluate("e=>e.matches(':focus-visible')")
            touch=trigger.bounding_box()
            assert min(touch['width'],touch['height'])>=44,touch
            page.keyboard.press('Enter')
        expect(options).to_have_count(8)
        assert options.evaluate_all('els=>els.map(e=>e.dataset.lightOption)')==CLOCK_OPTIONS
        bounds=[option.bounding_box() for option in options.all()]
        assert min(min(row['width'],row['height']) for row in bounds)>=44,bounds
        if width==1440:
            assert len({round(row['y']) for row in bounds})==1,bounds
        # The icon has no text run. Sample its actual color and frosted fill as well.
        top=text_contrast(page,'.spaces-head :is(.spaces-back,.spaces-heading h2,.spaces-search,.room-hours-label,[data-light-option],.sound-trigger)')
        if width<500:
            rgb=trigger.evaluate("e=>getComputedStyle(e).color.match(/\\d+/g).slice(0,3).map(Number)")
            img=Image.open(BytesIO(page.screenshot(scale='css',animations='disabled',
                style='.room-clock-icon { visibility:hidden !important }'))).convert('RGB')
            xy=(round(touch['x']+touch['width']/2),round(touch['y']+touch['height']/2))
            bg=img.getpixel(xy)
            top.append(dict(text='光照图标',ratio=ratio(rgb,bg),worstPointCss=xy,foreground=rgb,compositedBackground=bg))
        assert top and min(r['ratio'] for r in top)>=8,top
        selected=header.get_by_role('radio',checked=True)
        if width==1440:
            selected.focus()
        expect(selected).to_be_focused()
        page.keyboard.press('End')
        expect(canvas).to_have_attribute('data-light-time',CLOCKS['late_night'])
        page.keyboard.press('Home')
        expect(options.first).to_have_attribute('aria-checked','true')
        if width<500:
            page.keyboard.press('Escape')
            expect(trigger).to_be_focused()
            expect(trigger).to_have_attribute('aria-expanded','false')
            page.keyboard.press('Enter')
            page.keyboard.press('Enter')
            expect(trigger).to_be_focused()
            expect(trigger).to_have_attribute('aria-expanded','false')
        page.evaluate("(clock)=>localStorage.setItem('v11:lighting-mode:1',clock)",'auto')
        page.reload()
        canvas=settled(page,True)
        expect(canvas).to_have_attribute('data-light-time',CLOCKS[clock])
        folder=open_folder(page,'005')
        folder.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
        ink=text_contrast(page,INK)
        assert ink and min(r['ratio'] for r in ink)>=9.5,ink
        folder.screenshot(path=raw/f'dossier-{width}-{clock}.png')
        return dict(chrome=top,dossier=ink,optionBounds=bounds,keyboard=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for side in ('candidate','previous'):
        parser.add_argument('--'+side+'-url',required=True,type=local_url)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    raw=args.out/'raw'
    raw.mkdir(parents=True,exist_ok=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=args.previous_url,out=args.out))
    result={'pairs':{},'narrow':{},'dark':{}}
    with sync_playwright() as engine:
        audit.browser,exe=launch(engine.chromium,None)
        result['browser']=[exe,audit.browser.version]
        result['clocks']=seven_clocks(audit,args.out,raw)
        print('seven clocks PASS',flush=True)
        folder_pairs=[]
        cases=[
            ('01_052_1440_afternoon','052',1440,'afternoon','overview'),
            ('02_052_1440_night','052',1440,'night','overview'),
            ('03_005_1440_flight','005',1440,'night','flight'),
            ('04_052_390_night','052',390,'night','overview'),
            ('05_005_dossier_day_night','005',1440,'afternoon','folder'),
            ('05_005_dossier_day_night','005',1440,'night','folder'),
        ]
        for key,alias,width,clock,state in cases:
            audit.current=key+'-'+clock
            rows=[]; frames=[]
            for tag,url in [('Gate D',args.previous_url),('Gate D-2',args.candidate_url)]:
                file=raw/f"{audit.current}-{tag.replace(' ','-')}.png"
                rows.append(capture(audit,url,alias,width,clock,state,file))
                suffix='-canvas' if state=='flight' else '-full'
                frames.append((file if state=='folder' else file.with_stem(file.stem+suffix),
                               f'{tag}   人物{alias}   {CLOCKS[clock]}'))
            assert rows[0]==rows[1],rows
            result['pairs'][audit.current]=rows
            if state=='folder':
                folder_pairs.extend(frames)
            else:
                tile=(390,844) if width==390 else (780,490) if state=='overview' else (910,385)
                plates(frames,args.out/(key+'.png'),tile=tile)
            print(audit.current,'PASS',flush=True)
        plates(folder_pairs,args.out/'05_005_dossier_day_night.png',tile=(750,460))
        for width,alias in ((390,'052'),(360,'005')):
            for clock in ('afternoon','night'):
                audit.current=f'layout-{width}-{clock}'
                result['narrow'][audit.current]=narrow(audit,width,alias,clock)
        for width,clock in [(1440,clock) for clock in DARK]+[(390,'night'),(360,'night')]:
            audit.current=f'ink-{width}-{clock}'
            result['dark'][audit.current]=audit_controls(audit,width,clock,raw)
            print(audit.current,'PASS',flush=True)
        audit.browser.close()
    for key in ('errors','warnings','pageErrors','externalRequestLog'):
        result[key]=audit.report[key]
        assert not result[key],result[key]
    (args.out/'gate-d2.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
