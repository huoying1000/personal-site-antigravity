"""Capture title/selection samples and the waits on a loopback production preview."""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
URL = sys.argv[1]
assert urlparse(URL).hostname in {"127.0.0.1", "localhost", "::1"}
INIT = """
const nativeFetch = window.fetch;
window.fetch = async function(input, ...args) {
  if (String(input).includes('room-c2') && window.holdModel) await window.holdModel;
  return nativeFetch.call(this,input,...args);
};
window.holdModel = new Promise(resolve => { window.deliver = resolve; });
window.addEventListener('pagehide', () => sessionStorage.setItem('fallbackCurrent',
  document.querySelector('.realm-menu [aria-current=page]')?.dataset.focusKey || ''));
"""
RECORDER = """
() => {
  window.samples = [];
  function sample(now) {
    const heading = document.querySelector('.realm-menu h1');
    samples.push({at:now, phase:__v18Debug.realmHost().state,
      title:heading.firstChild.textContent, opacity:Number(getComputedStyle(heading).opacity),
      duration:getComputedStyle(heading).transitionDuration,
      current:document.querySelector('[aria-current=page]')?.dataset.focusKey});
    window.reviewFrame = requestAnimationFrame(sample);
  }
  requestAnimationFrame(sample);
}
"""
def run(browser, width, height, reduced):
    ctx=browser.new_context(viewport={"width":width,"height":height}, is_mobile=width<600,
                            has_touch=width<600, reduced_motion="reduce" if reduced else "no-preference")
    ctx.add_init_script(INIT)
    ctx.add_init_script("localStorage.setItem('v11:lighting-mode:1','afternoon')")
    page=ctx.new_page()
    page.goto(URL+"?v18=1&debug=1")
    page.wait_for_function("window.__v18Debug?.realmHost().state==='LIVE_IDLE'")
    page.evaluate("document.fonts.ready")
    page.evaluate(RECORDER)
    link=lambda key: page.locator(f'.realm-menu a[data-focus-key="{key}"]')
    link("conservatory").click()
    page.wait_for_selector('.realm-freeze div')
    page.wait_for_timeout(650)
    line=page.locator('.realm-freeze div')
    wait_style=line.evaluate("""el=>{
      const cs=getComputedStyle(el), box=el.getBoundingClientRect(), cover=el.parentElement.getBoundingClientRect();
      return {ink:cs.color,opacity:cs.opacity,font:cs.fontFamily,size:cs.fontSize,bg:cs.backgroundColor,
        center:(box.left+box.right)/2, bottom:(cover.bottom-box.bottom)/cover.height,height:box.height};
    }""")
    if reduced:
        assert wait_style["bg"]=="rgba(0, 0, 0, 0)" and wait_style["size"]=="15px"
        assert abs(wait_style["bottom"]-.06)<.001 and abs(wait_style["center"]-width/2)<1
        assert wait_style["opacity"]=="0.4" and "V18 Fangsong" in wait_style["font"]
    else:
        assert wait_style["height"]==1 and wait_style["bottom"]==0
        page.screenshot(path=OUT/f"{width}-wait-line.png")
    link("archive").click()
    page.wait_for_function("document.querySelector('[aria-current=page]').dataset.focusKey==='archive'")
    retargeted=line.evaluate("el=>getComputedStyle(el).color")
    assert retargeted=="rgb(29, 35, 40)"
    page.evaluate("window.deliver()")
    page.wait_for_function("__v18Debug.realmHost().realm==='archive' && __v18Debug.realmHost().state==='LIVE_IDLE'")
    page.wait_for_timeout(360)
    samples=page.evaluate("() => {cancelAnimationFrame(reviewFrame); return samples}")
    if reduced: assert all(s["opacity"]==1 for s in samples)
    else:
        old=[s for s in samples if s["title"]=="采光书房" and s["phase"]=="APPROACH"]
        assert any(0<s["opacity"]<1 and s["current"]=="conservatory" for s in old)
        assert any(s["opacity"]==0 for s in old)
        assert any(s["duration"]==("0.33s" if width<600 else "0.39s") for s in old)
        assert any(s["title"]=="人物档案馆" and s["duration"]=="0.32s" and 0<s["opacity"]<1
                   for s in samples)
    assert samples[-1]["current"]=="archive" and samples[-1]["opacity"]==1
    page.route("**/desk-v17.glb",lambda route:route.fulfill(status=404,body="missing"))
    link("study").click()
    page.wait_for_url("**/stories.html")
    fallback=page.evaluate("sessionStorage.getItem('fallbackCurrent')")
    assert fallback=="magazine"
    ctx.close()
    return {"viewport":[width,height],"reduced":reduced,"wait":wait_style,"retargetedInk":retargeted,
            "fallbackCurrent":fallback,"samples":samples}

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="msedge",args=["--enable-unsafe-swiftshader"])
    rows=[run(browser,w,h,r) for w,h in [(1440,900),(390,844)] for r in (False,True)]
    browser.close()
    (OUT/"transition-samples.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
