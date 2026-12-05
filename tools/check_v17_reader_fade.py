"""Verify the reader's 180ms opacity handoff and focus in both fallback modes."""
import json
from pathlib import Path
from contextlib import ExitStack
from playwright.sync_api import sync_playwright
from check_v17_gate_b2_turn import serve,launch,ENTRY,READ

def main():
    root=Path(__file__).resolve().parents[1]
    out=root/'交付/V17_视觉验收/GateB2'
    notes=[]
    with ExitStack() as stack,sync_playwright() as pw:
        url=serve(stack,root/'回退预览/13.6/冻结')
        browser,_=launch(pw.chromium,None)
        for mode in ('reduced','no-webgl'):
            p=browser.new_page(viewport=dict(width=390,height=844),has_touch=True,
                               reduced_motion='reduce' if mode=='reduced' else 'no-preference')
            if mode=='no-webgl':
                p.add_init_script("""const native=HTMLCanvasElement.prototype.getContext;
                  HTMLCanvasElement.prototype.getContext=function(kind,...args){
                    return kind.includes('webgl') ? null : native.call(this,kind,...args)}""")
            p.goto(url)
            if mode=='no-webgl':
                p.wait_for_function("document.documentElement.dataset.deskGraphics==='unavailable'")
            p.locator(ENTRY).tap()
            p.locator(READ).wait_for()
            details=p.locator('.reader-overlay:not([inert])').evaluate("""el=>({
              name:getComputedStyle(el).animationName, duration:getComputedStyle(el).animationDuration,
              id:el.querySelector('article').dataset.storyId, graphics:document.documentElement.dataset.deskGraphics||null
            })""")
            assert details['name']=='reader-simple-in' and details['duration']=='0.18s' and details['id']=='P110',details
            p.keyboard.press('Escape')
            p.wait_for_function("document.activeElement.matches('[data-desk-entry=story]')")
            notes.append(dict(mode=mode,restored='story',**details))
            p.close()
        browser.close()
    (out/'fallback.json').write_text(json.dumps(notes,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
