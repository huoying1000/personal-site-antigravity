"""Edge proof for the 12 scatter layouts and the 3D paper surface."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from check_v17_gate_c2 import fixed_time, text_contrast
from check_v17_gate_d2 import plates
from site_audit import Audit, VIEWPORTS, launch, local_url
from v17_visual_audit import contrast, delta

VIEWPORTS.update({1024:(768,1),760:(900,1)})
BOXES = """stage=>{
  const box=e=>{const {left,top,right,bottom}=e.getBoundingClientRect();return {left,top,right,bottom}};
  const bounds=box(stage);
  const cards=[...stage.querySelectorAll('.fragment-lift,.sticker')].map(e=>[e.closest('button').dataset.storyId,box(e)]);
  const hits=[],clips=[];
  for(const [i,[id,a]] of cards.entries()){
    if(a.left<bounds.left-.5||a.right>bounds.right+.5||a.top<bounds.top-.5||a.bottom>bounds.bottom+.5)clips.push(id);
    for(const [key,b] of cards.slice(i+1)){
      if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>.5 &&
         Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>.5)hits.push([id,key]);
    }
  }
  return {hits,clips,overflowX:document.documentElement.scrollWidth-innerWidth,cards,bounds};
}"""


def enter(audit,page,clock,base=None):
    fixed_time(page,clock)
    audit.goto(page,'fragments',base=base)
    stage=page.locator('.scatter-stage')
    expect(stage.locator('.fragment')).to_have_count(4)
    page.evaluate('document.fonts.ready')
    return stage


def check_boxes(stage):
    row=stage.evaluate(BOXES)
    assert row['hits']==row['clips']==[] and row['overflowX']==0,row
    return row


def idle(page):
    page.wait_for_function("""()=>document.getAnimations().every(a=>a.playState!=='running'||a.effect?.getTiming().iterations===Infinity)""")
    page.wait_for_timeout(260)


def motion(page,stage,reduced):
    card=stage.locator('.fragment').nth(1)
    lift=card.locator('.fragment-lift')
    card.scroll_into_view_if_needed()
    rect=card.bounding_box()
    before=lift.evaluate('e=>getComputedStyle(e).transform')
    page.mouse.move(rect['x']+rect['width']*.78,rect['y']+rect['height']*.32)
    page.wait_for_timeout(440)
    after=lift.evaluate('e=>getComputedStyle(e).transform')
    assert before=='none'
    if reduced:
        assert after=='none',after
    else:
        assert after.startswith('matrix3d('),after
        m=list(map(float,after[9:-1].split(',')))
        assert m[14]==18 and abs(m[2])>.02 and abs(m[6])>.02,m
        check_boxes(stage)
    return dict(before=before,after=after)


def main():
    ap=argparse.ArgumentParser()
    for side in ('candidate','baseline'):
        ap.add_argument('--'+side+'-url',required=True,type=local_url)
    ap.add_argument('--out',required=True,type=Path)
    args=ap.parse_args()
    raw=args.out/'raw'
    raw.mkdir(exist_ok=True,parents=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=args.baseline_url,out=args.out))
    result=dict(layouts={},comparisons={})
    with sync_playwright() as engine:
        audit.browser,exe=launch(engine.chromium,None)
        result['browser']=[exe,audit.browser.version]
        for width in (1440,1024,760,390):
            with audit.page(width) as page:
                stage=enter(audit,page,'15:30')
                for i in range(1,4):
                    if i>1:
                        page.get_by_role('button',name='下一组故事').click()
                        expect(stage).to_have_attribute('aria-label',f'第{i}组故事')
                    idle(page)
                    result['layouts'][f'{width}-{i}']=check_boxes(stage)
        print('12 layouts PASS',flush=True)
        for width,clock,tag in ((1440,'15:30','day'),(1440,'21:30','night'),(390,'21:30','narrow')):
            gallery=[]; shots=[]
            for label,base in (('V16',args.baseline_url),('V17',args.candidate_url)):
                with audit.page(width,base=base) as page:
                    stage=enter(audit,page,clock,base)
                    idle(page)
                    path=raw/f'{tag}-{label}.png'
                    frame=Image.open(BytesIO(stage.screenshot(path=path,scale='css'))).convert('RGB')
                    gallery.append((path,f'{label}  {width}  {clock}'))
                    shots.append(frame)
                    if label=='V17':
                        # Axis-aligned glyph rectangles extend beyond the rotated paper.
                        # Flatten just the card angle for the ink-on-stock samples.
                        alignment=page.add_style_tag(content='''
                            .scatter-stage :is(.fragment,.sticker) {transform:none!important}
                            .scatter-stage .fragment-caption small[data-gate-contrast] {color:transparent!important}
                        ''')
                        ink=text_contrast(page,'.scatter-stage :is(.fragment-caption span,.fragment-caption small,.sticker-small,.sticker-question,.sticker-hint)')
                        alignment.evaluate('e=>e.remove()')
                        assert ink and min(row['ratio'] for row in ink)>=4.5,[(r['text'],r['ratio']) for r in ink]
                        result.setdefault('ink',{})[tag]=ink
            score=delta(*shots)['oneMinusSsim']
            result['comparisons'][tag]=dict(delta=score,nightContrast=contrast(shots[1]))
            if width==1440:
                assert score>=.18,(tag,score)
            plates(gallery,args.out/f'16_1_scatter_3d_{tag}.png',tile=(690,760))
        for reduced in (False,True):
            with audit.page(1440,reduced=reduced) as page:
                stage=enter(audit,page,'15:30')
                idle(page)
                result['reduced' if reduced else 'tilt']=motion(page,stage,reduced)
                if not reduced:
                    stage.screenshot(path=args.out/'16_1_scatter_3d_tilt.png',scale='css')
                    page.mouse.move(1,1)
                    expect(stage.locator('[data-paper-lift]')).to_have_count(0)
                    page.wait_for_function("getComputedStyle(document.querySelectorAll('.fragment-lift')[1]).transform==='none'")
        audit.browser.close()
    for k in ('errors','warnings','pageErrors','externalRequestLog'):
        result[k]=audit.report[k]
        assert not result[k],result[k]
    (args.out/'scatter.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('PASS',flush=True)

if __name__=='__main__':
    main()
