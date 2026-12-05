"""Production Edge proof for the twelve-node, three-layer paper astrolabe."""
import argparse
from io import BytesIO
import json
import re
from pathlib import Path
from types import SimpleNamespace

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from check_v17_gate_c2 import fixed_time, text_contrast
from check_v17_gate_d2 import plates
from check_v17_pinboard import CLOCKS
from site_audit import Audit, launch, local_url
from v17_visual_audit import delta

LAYER_STATE = """els=>els.map(e=>{
  const m=new DOMMatrix(getComputedStyle(e).transform);
  return {name:e.dataset.dialLayer,x:m.m41,y:m.m42};
})"""
BOUNDS = """dial=>{
  const b=e=>{const {left,top,right,bottom,width,height}=e.getBoundingClientRect();return {left,top,right,bottom,width,height}};
  const shell=b(dial.closest('.atlas-panel'));
  const rows=[...dial.querySelectorAll('button')].map(e=>({id:e.dataset.atlasId,...b(e)}));
  const hits=[];
  for(const [i,a] of rows.entries()) for(const other of rows.slice(i+1)){
    if(Math.min(a.right,other.right)-Math.max(a.left,other.left)>.5 &&
       Math.min(a.bottom,other.bottom)-Math.max(a.top,other.top)>.5)hits.push([a.id,other.id]);
  }
  const clipped=rows.filter(a=>a.left<shell.left||a.right>shell.right||a.top<shell.top||a.bottom>shell.bottom);
  return {rows,hits,clipped,overflow:document.documentElement.scrollWidth-innerWidth};
}"""


def load_atlas(audit,page,period,base=None):
    fixed_time(page,CLOCKS[period])
    audit.goto(page,'fragments',base=base)
    pane=page.locator('.atlas-panel')
    expect(pane.locator('.atlas-node')).to_have_count(12)
    page.evaluate('document.fonts.ready')
    return pane


def check_interactions(audit,width,reduced=False):
    with audit.page(width,reduced=reduced) as page:
        pane=load_atlas(audit,page,'night')
        dial=pane.locator('.astrolabe')
        state=dial.evaluate(BOUNDS)
        assert state['hits']==state['clipped']==[] and state['overflow']==0,state
        assert min(min(r['width'],r['height']) for r in state['rows'])>=44,state
        node=pane.locator('[data-atlas-id=P105]')
        node.focus()
        expect(node).to_be_focused()
        expect(pane.locator('[data-atlas-preview=P105]')).to_be_visible()
        expect(pane.locator('[data-track=P105]')).to_have_attribute('data-lit','true')
        box=dial.bounding_box()
        page.mouse.move(box['x']+.73*box['width'],box['y']+.68*box['height'])
        page.wait_for_timeout(430)
        layers=dial.locator('[data-dial-layer]').evaluate_all(LAYER_STATE)
        if width<=760 or reduced:
            assert all(r['x']==r['y']==0 for r in layers),layers
        else:
            assert all(r['x']>0 and r['y']>0 for r in layers),layers
            for pos in ('x','y'):
                assert abs(layers[0][pos]/layers[1][pos]-.5)<.01,layers
                assert abs(layers[2][pos]/layers[1][pos]-(1.15/.70))<.01,layers
        node.focus()
        page.keyboard.press('Enter')
        expect(page.locator('.reader-panel[data-story-id=P105]')).to_be_visible()
        page.keyboard.press('Escape')
        expect(node).to_be_focused()
        index=pane.locator('.astrolabe-index')
        index.locator('summary').click()
        expect(index.locator('button')).to_have_count(12)
        assert index.locator('button').evaluate_all('els=>els.every(e=>e.getBoundingClientRect().height>=44)')
        return dict(bounds=state,layers=layers,returnFocus=True,index=12)


def verify_story_routes(audit):
    with audit.page(1440,reduced=True) as page:
        pane=load_atlas(audit,page,'afternoon')
        nodes=pane.locator('[data-atlas-id]')
        ids=nodes.evaluate_all('els=>els.map(e=>e.dataset.atlasId)')
        assert len(ids)==len(set(ids))==12,ids
        for key in ids:
            source=pane.locator(f'[data-atlas-id={key}]')
            source.press('Enter')
            expect(page).to_have_url(re.compile(f'#story={key}$'))
            page.go_back()
            expect(page).to_have_url(re.compile('#fragments$'))
            expect(source).to_be_focused()
        return ids


def compare(audit,args,raw,width,period,tag):
    shots=[]; frames=[]
    for label,base in [('V16',args.baseline_url),('V17',args.candidate_url)]:
        with audit.page(width,base=base) as page:
            pane=load_atlas(audit,page,period,base)
            target=pane.locator('[data-atlas-id=P105]') if label=='V17' else pane.locator('.atlas-node').nth(1)
            target.focus()
            if label=='V17':
                expect(pane.locator('[data-atlas-preview=P105]')).to_be_visible()
            frame=raw/f'{tag}-{label}.png'
            image=Image.open(BytesIO(pane.screenshot(path=frame,scale='css'))).convert('RGB')
            shots.append(image)
            frames.append((frame,f'{label}  {width}  {CLOCKS[period]}'))
            if label=='V17':
                ink=text_contrast(page,'.astrolabe-ticket :is(span,strong,small)')
                assert ink and min(r['ratio'] for r in ink)>=4.5,ink
    # Use the common rectangle at the same CSS pixel scale. Keep full frames in the montage.
    roi=(0,0,min(im.width for im in shots),min(im.height for im in shots))
    score=delta(*(im.crop(roi) for im in shots))['oneMinusSsim']
    if width==1440:
        assert score>=.18,(tag,score)
    plates(frames,args.out/f'16_2_atlas_astrolabe_{tag}.png',tile=(560,920) if width==1440 else (390,660))
    return dict(delta=score,roiCss=roi,ink=ink)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for side in ('candidate','baseline'):
        parser.add_argument('--'+side+'-url',required=True,type=local_url)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    raw=args.out/'raw'
    raw.mkdir(exist_ok=True,parents=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=args.baseline_url,out=args.out))
    result=dict(interaction={},comparisons={},clocks={})
    with sync_playwright() as pw:
        audit.browser,exe=launch(pw.chromium,None)
        result['browser']=[exe,audit.browser.version]
        for width,reduced in [(1440,False),(1440,True),(390,False),(360,False)]:
            result['interaction'][f'{width}-{reduced}']=check_interactions(audit,width,reduced)
            print(width,reduced,'interaction PASS',flush=True)
        result['storyRoutes']=verify_story_routes(audit)
        print('12 story routes PASS',flush=True)
        for width,period,tag in [(1440,'afternoon','day'),(1440,'night','night'),(390,'night','390'),(360,'afternoon','360')]:
            result['comparisons'][tag]=compare(audit,args,raw,width,period,tag)
            print(tag,'comparison PASS',flush=True)
        period_frames=[]
        for period,time in CLOCKS.items():
            with audit.page() as page:
                pane=load_atlas(audit,page,period)
                expect(page.locator('html')).to_have_attribute('data-period',period)
                result['clocks'][period]=pane.evaluate("p=>getComputedStyle(p).getPropertyValue('--dial-light').trim()")
                path=raw/f'clock-{period}.png'
                pane.locator('.astrolabe').screenshot(path=path,scale='css')
                period_frames.append((path,time))
        assert len(set(result['clocks'].values()))==7
        plates(period_frames,args.out/'16_2_atlas_astrolabe_seven_clocks.png',columns=4,tile=(306,306))
        audit.browser.close()
    for k in ('errors','warnings','pageErrors','externalRequestLog'):
        result[k]=audit.report[k]
        assert not result[k],result[k]
    (args.out/'atlas.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('PASS',flush=True)


if __name__=='__main__':
    main()
