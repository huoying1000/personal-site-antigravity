"""Production Edge evidence for the shared gallery palette and secondary routes."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace
from playwright.sync_api import expect, sync_playwright

from check_v17_gate_c2 import fixed_time, text_contrast
from check_v17_gate_d2 import plates
from site_audit import Audit, launch, local_url

SCREENS={
    'content':('.content-page h1,.content-head p,.content-head button,.content-tabs button,.content-tabs button span,.content-row-date,.content-row strong,.content-row-line,.content-count'),
    'index':('.story-index button span:not([aria-hidden]),.story-index button small'),
    'search':('.search-close,.search-group h2,.search-item-title,.search-item-meta,.search-item-sub,.search-mark,.search-foot span'),
    'ask':('.ask-head h2,.ask-head button,.ask-sheet label,.ask-slot button,.ask-topics button,.ask-state,.ask-tickets strong,.ask-ticket-meta,.ask-ticket-reason,.ask-ticket-extract,.ask-ticket-id'),
}


def ready(audit,page,key,width):
    if key=='content':
        audit.goto(page)
        page.locator('[data-desk-entry=work]').click()
        return page.locator('.content-shell')
    if key=='index':
        audit.goto(page,'fragments')
        page.get_by_role('button',name='目录',exact=True).filter(visible=True).first.click()
        panel=page.locator('.story-index')
        panel.evaluate('''e=>{
          const header=document.querySelector('.fragments-header');
          const offset=getComputedStyle(header).position==='sticky'?header.offsetHeight+8:8;
          window.scrollBy(0,e.getBoundingClientRect().top-offset);
        }''')
        return panel
    if key=='search':
        audit.goto(page)
        origin=page.locator('.cover-search')
        origin.focus()
        page.keyboard.press('Control+k')
        panel=page.locator('.search-panel')
        field=panel.locator('input')
        expect(field).to_be_focused()
        field.fill('人物052')
        expect(panel.locator('mark').first).to_be_visible()
        field.press('ArrowDown')
        expect(panel.locator('.search-group button').first).to_be_focused()
        return panel
    audit.goto(page,ask='1')
    page.locator('[data-ask-launch]').click()
    panel=page.locator('.ask-desk')
    panel.locator('input').fill('活动计分规则')
    panel.locator('[data-ask-submit]').click()
    expect(panel.locator('[data-ask-result]').first).to_be_visible()
    return panel


def check_clock(panel,page,width):
    hours=panel.locator('.room-hours')
    trigger=hours.locator('.room-hours-trigger')
    if width<=900:
        trigger.press('Enter')
    radios=hours.get_by_role('radio')
    expect(radios).to_have_count(8)
    for radio in radios.all():
        b=radio.bounding_box()
        assert min(b['width'],b['height'])>=44,b
        assert b['x']>=0 and b['x']+b['width']<=width+1,b
    hours.get_by_role('radio',checked=True).focus()
    page.keyboard.press('End')
    expect(page.locator('html')).to_have_attribute('data-period','late_night')
    assert page.locator('meta[name=theme-color]').get_attribute('content')=='#181313'
    page.keyboard.press('Home')
    expect(radios.first).to_have_attribute('aria-checked','true')
    if width<=900:
        expect(radios.first).to_be_focused()
        page.keyboard.press('Escape')
        expect(trigger).to_be_focused()
        expect(trigger).to_have_attribute('aria-expanded','false')


def check_close(audit,page,key,panel):
    if key=='search':
        field=panel.locator('input')
        probe='<img data-ui-probe>'
        field.fill(probe)
        expect(panel.get_by_text(probe,exact=False)).to_be_visible()
        assert panel.locator('[data-ui-probe]').count()==0
        field.press('Escape')
        expect(page.locator('.cover-search')).to_be_focused()
    elif key=='ask':
        panel.locator('[data-ask-close]').press('Escape')
        expect(panel).not_to_be_visible()
        expect(page.locator('[data-ask-launch]')).to_be_focused()
    elif key=='content':
        origin=panel.locator('.content-global-search')
        origin.press('Enter')
        expect(page.locator('.search-panel input')).to_be_focused()
        page.keyboard.press('Escape')
        expect(origin).to_be_focused()
    elif key=='index':
        row=panel.locator('[data-story-id=P105]')
        row.press('Enter')
        expect(page.locator('#reader-body')).to_be_visible()
        page.keyboard.press('Escape')
        expect(row).to_be_focused()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--candidate-url',required=True,type=local_url)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    raw=args.out/'raw'
    raw.mkdir(parents=True,exist_ok=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=None,out=args.out))
    result={'screens':{}}
    with sync_playwright() as pw:
        audit.browser,engine=launch(pw.chromium,None)
        result['browser']=[engine,audit.browser.version]
        for key,selector in SCREENS.items():
            frames=[]
            for width,clock in [(1440,'15:30'),(1440,'21:30'),(390,'15:30'),(390,'21:30'),(360,'21:30')]:
                tag=f'{key}-{width}-{clock.replace(":","")}'
                audit.current=tag
                with audit.page(width) as page:
                    fixed_time(page,clock)
                    panel=ready(audit,page,key,width)
                    expect(panel).to_be_visible()
                    page.evaluate('document.fonts.ready')
                    page.wait_for_timeout(300)
                    assert page.evaluate('document.documentElement.scrollWidth===innerWidth'),tag
                    shot=raw/(tag+'.png')
                    page.screenshot(path=shot,scale='css',animations='disabled')
                    ink=text_contrast(page,selector)
                    assert ink and min(r['ratio'] for r in ink)>=4.5,(tag,[(r['text'],round(r['ratio'],2)) for r in ink if r['ratio']<4.5])
                    if width==390 or width==1440:
                        frames.append((shot,f'{width}   {clock}'))
                    if key!='index':
                        check_clock(panel,page,width)
                    check_close(audit,page,key,panel)
                    result['screens'][tag]=dict(ink=ink,overflow=0,interaction=True)
                print(tag,'PASS',flush=True)
            plates(frames,args.out/f'16_3_secondary_unified_{key}.png',tile=(710,445))
        audit.browser.close()
    for k in ('errors','warnings','pageErrors','externalRequestLog'):
        result[k]=audit.report[k]
        assert not result[k],result[k]
    (args.out/'secondary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main()
