"""Run against the production preview: python verify_review.py http://127.0.0.1:4419/"""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
URL = sys.argv[1]
assert urlparse(URL).hostname in {"localhost", "127.0.0.1", "::1"}
READY = "id => window.__v18Debug?.realmHost().state==='LIVE_IDLE' && __v18Debug.realmHost().realm===id"
OBSERVE = """
window.__THREE_DEVTOOLS__ = new EventTarget();
__THREE_DEVTOOLS__.addEventListener('observe', ({detail}) => {
  if (!detail.isScene) return;
  detail.onAfterRender = (renderer, scene, camera) => {
    window.roomBounds = () => {
      const root = scene.getObjectByName('C1_Room');
      const bounds = [Infinity, -Infinity];
      const width = renderer.domElement.clientWidth;
      root.traverseVisible(mesh => {
        if (!mesh.isMesh) return;
        const vertices = mesh.geometry.attributes.position, point = mesh.position.clone();
        for (let i=0; i<vertices.count; i++) {
          point.fromBufferAttribute(vertices,i).applyMatrix4(mesh.matrixWorld).project(camera);
          const x = (1+point.x)*width/2;
          bounds[0] = Math.min(bounds[0],x); bounds[1] = Math.max(bounds[1],x);
        }
      });
      return {left:bounds[0], right:bounds[1], screen:innerWidth, ratio:(bounds[1]-bounds[0])/innerWidth};
    };
  };
});
"""
def link(page, target):
    return page.locator(f'.realm-menu a[data-focus-key="{target}"]')

def capture(page, name):
    page.evaluate("document.fonts.ready")
    page.screenshot(path=OUT / f"{name}.png")

def focus_state(page):
    return page.evaluate("""() => ({focus:document.activeElement.dataset.focusKey,
      outline:getComputedStyle(document.activeElement).outlineStyle,
      current:document.querySelector('[aria-current=page]').dataset.focusKey})""")

def wait(page, target):
    page.wait_for_function(READY, arg=target)
    page.wait_for_timeout(360)

def font_check(session):
    root = session.send("DOM.getDocument")["root"]["nodeId"]
    node = session.send("DOM.querySelector", {"nodeId": root, "selector": ".realm-menu h1"})["nodeId"]
    return session.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]

def sample(browser, width, height):
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1,
                              is_mobile=width<600, has_touch=width<600)
    ctx.add_init_script(OBSERVE)
    period = "night" if width<600 else "afternoon"
    ctx.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{period}')")
    page = ctx.new_page()
    page.goto(URL+"?v18=1&debug=1")
    wait(page, "study")
    session = ctx.new_cdp_session(page)
    session.send("DOM.enable")
    session.send("CSS.enable")
    rooms = {}
    for target in ("study", "conservatory", "archive"):
        if target != "study":
            link(page,target).click()
            wait(page,target)
        name = f"{width}-{period}-{target}"
        capture(page, name)
        fonts = font_check(session)
        title = page.locator("h1").evaluate("el=>el.firstChild.textContent")
        assert any(f["isCustomFont"] and f["glyphCount"] == len(title) and
                   f["familyName"] == "V18 Display" for f in fonts), fonts
        rooms[target] = {"title":title, "fonts":fonts}
        if width==1440 or target=="study":
            stage=page.locator(".realm-stage").bounding_box()
            region=(0, 0, int(stage["width"]), int(stage["height"]))
            with Image.open(OUT.parent/"19.1b"/f"{name}.png") as old, Image.open(OUT/f"{name}.png") as new:
                diff=ImageChops.difference(old.convert("RGB").crop(region),new.convert("RGB").crop(region))
                assert diff.getbbox() is None, (name,diff.getbbox())
            rooms[target]["canvasComparison"]={"region":region,"differingPixels":0}
        if target != "study":
            bounds = page.evaluate("roomBounds()")
            rooms[target]["bounds"] = bounds
            assert bounds["left"]>0 and bounds["right"]<width
            if width<600:
                assert bounds["ratio"]>=.80, bounds
        if width==1440:
            box = page.locator("h1").bounding_box()
            with Image.open(OUT/f"{name}.png") as image:
                box = (int(box["x"])-3,int(box["y"])-5,
                       int(box["x"]+box["width"])+6,int(box["y"]+box["height"])+4)
                crop=image.crop(box)
                crop.resize((crop.width*2,crop.height*2), Image.Resampling.NEAREST).save(OUT/f"title-{target}-200.png")
    result={"rooms":rooms, "mouse":focus_state(page)}
    assert result["mouse"]["outline"]=="none"
    if width == 1440:
        page.keyboard.press("Shift+Tab")
        page.keyboard.press("Enter")
        wait(page,"conservatory")
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        wait(page,"archive")
        result["keyboard"]=focus_state(page)
        assert result["keyboard"]=={"focus":"archive","current":"archive","outline":"solid"}
        capture(page,"1440-archive-keyboard")
        link(page,"conservatory").evaluate("el=>el.click()")
        wait(page,"conservatory")
        result["script"]=focus_state(page)
        assert result["script"]=={"focus":"conservatory","current":"conservatory","outline":"none"}
    ctx.close()
    return result

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="msedge", args=["--enable-unsafe-swiftshader"])
    report={w:sample(browser,w,h) for w,h in [(1440,900),(390,844),(360,780)]}
    browser.close()
    (OUT/"projection-font-focus.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
