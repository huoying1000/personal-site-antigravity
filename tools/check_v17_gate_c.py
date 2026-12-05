"""Verify V17 room lighting, geometry interaction and resource release in Edge."""
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
import argparse
import json
import math

from playwright.sync_api import sync_playwright

from blender.check_v17_assets import serve
from check_v17_room_asset import physical_point
from check_v17_room_camera import enter, idle
from check_v17_room_stage import OUT, ROOT, TARGETS, select_room_light
from site_audit import Audit, launch
from v17_visual_audit import montage

CONTEXT_LOG = """(() => {
  window.roomResources = [];
  function liveHandles(gl, type) {
    const live = new Set();
    const create = gl['create'+type].bind(gl);
    const remove = gl['delete'+type].bind(gl);
    gl['create'+type] = function() {
      const value = create();
      if (value) live.add(value);
      return value;
    };
    gl['delete'+type] = function(value) {
      live.delete(value);
      return remove(value);
    };
    return live;
  }
  const original = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, ...args) {
    const gl = original.call(this, type, ...args);
    if (type !== 'webgl2' || !gl || !this.classList.contains('room-canvas') ||
        window.roomResources.some(data => data.gl === gl)) return gl;
    const data = { gl, canvas: this, lost: false,
      textures: liveHandles(gl,'Texture'), buffers: liveHandles(gl,'Buffer') };
    // Renderer setup is synchronous; the scene assets arrive after an awaited fetch.
    queueMicrotask(() => { data.fallbackTextures = new Set(data.textures); });
    window.roomResources.push(data);
    this.addEventListener('webglcontextlost', () => { data.lost = true; }, { once: true });
    return gl;
  };
})();"""


def collect(page, canvas):
    idle(page, canvas)
    return canvas.evaluate("""c => ({
      light: JSON.parse(c.dataset.lightApplied),
      time: c.dataset.lightTime, glow: c.dataset.roomGlow === 'true',
      shadow: c.dataset.lightShadowMap, buffer: c.dataset.lightBuffer,
      ambient: +c.dataset.roomAmbient, focus: +c.dataset.roomFocus,
      gpu: c.dataset.roomRenderer, frames: +c.dataset.roomFrames,
      geometries: +c.dataset.roomGeometries, textures: +c.dataset.roomTextures,
      submitMs: +c.dataset.roomSubmitMs,
    })""")


def clock(page, mode):
    select_room_light(page, mode)
    canvas=page.locator('.room-stage[data-status=ready] canvas')
    if canvas.count() and canvas.get_attribute('data-beam') is not None:
        page.wait_for_function("mode=>document.querySelector('.room-canvas')?.dataset.lightMode===mode",arg=mode)
        # idle() alone can sample two quiet frames before the new clock's first paint.
        # Wait out the specified 480 ms fade, then cross a full browser paint boundary.
        page.evaluate("()=>new Promise(r=>setTimeout(()=>requestAnimationFrame(()=>requestAnimationFrame(r)),500))")


def open_target(page, key):
    page.locator(f'[data-room-hotspot="{key}"]').click()
    page.locator('.room-stage[data-phase=reading]').wait_for()


def back(page, key):
    page.locator(".room-caption").get_by_role("button", name="← 回到全景", exact=True).click()
    page.wait_for_function("id=>document.activeElement.dataset.roomHotspot===id", arg=key)


def inspect_lights(audit, data, raw, width):
    with audit.page(width) as page:
        page.context.new_cdp_session(page).send("Emulation.setTimezoneOverride", {"timezoneId": "Asia/Shanghai"})
        page.clock.set_fixed_time(datetime.fromisoformat("2026-06-15T15:30:00+08:00"))
        c = enter(audit, page)
        row = data[str(width)] = {"periods": {}}
        for period in ("predawn", "morning", "noon", "day", "dusk", "night", "late_night"):
            clock(page, period)
            row["periods"][period] = collect(page, c)
            page.screenshot(path=raw / f"scene-{width}-{period}.png", animations="disabled")
        night = row["periods"]["night"]
        assert night["glow"] and not row["periods"]["noon"]["glow"]
        prefix = "2048x2048" if width == 1440 else "1024x1024"
        assert night["shadow"] == "lamp:"+prefix and row["periods"]["noon"]["shadow"] == "window:"+prefix
        clock(page, "night")
        for key in ("make", "together"):
            open_target(page, key)
            details = collect(page,c)
            assert details["focus"] == 1 and abs(details["ambient"]/night["ambient"] - .82) < .001
            assert page.locator("[data-room-reader]").is_visible()
            c.scroll_into_view_if_needed()
            page.screenshot(path=raw / f"scene-{width}-{key}-night.png", animations="disabled")
            row[key] = details
            back(page,key)
        if width == 1440:
            clock(page, "day")
            row["hover"] = {}
            for key in TARGETS:
                point = physical_point(c,key)
                assert point,key
                page.mouse.move(point["x"],point["y"])
                page.wait_for_function("""key => JSON.parse(
                    document.querySelector('.room-canvas').dataset.roomLift)[key] === .0055""",arg=key)
                settled = collect(page,c)
                lift = c.evaluate("(c,key)=>JSON.parse(c.dataset.roomLift)[key]", key)
                assert math.isclose(lift,.0055,abs_tol=.00001), (key,lift)
                if key == "make":
                    c.screenshot(path=raw/"hover-drawer.png")
                page.mouse.move(3,3)
                page.wait_for_function("""key => JSON.parse(
                    document.querySelector('.room-canvas').dataset.roomLift)[key] === 0""",arg=key)
                after = collect(page,c)
                assert after["frames"] > settled["frames"]
                assert c.evaluate("(c,key)=>JSON.parse(c.dataset.roomLift)[key]",key) == 0
                row["hover"][key] = {"liftMeters":lift,"beforeReleaseFrame":settled["frames"],"afterReleaseFrame":after["frames"]}


def resource_cycles(audit, exercise_day=False):
    samples = []
    with audit.page(init=CONTEXT_LOG) as page:
        c = enter(audit,page)
        for cycle in range(5):
            if cycle:
                page.evaluate("location.hash = 'spaces'")
                page.locator(".room-stage,.room-launch").first.wait_for()
                if page.locator(".room-launch").is_visible():
                    page.locator(".room-launch").click()
                c = page.locator(".room-stage[data-status=ready] canvas")
                c.wait_for()
                page.wait_for_function("Number(document.querySelector('.room-canvas')?.dataset.roomFrames)>0")
            daylight_assets = {}
            if exercise_day:
                # Allocate the daylight shaft and mote buffers on every visit,
                # including visits which restored the preceding manual night setting.
                clock(page,"day")
                page.wait_for_function("document.querySelector('.room-canvas')?.dataset.dust==='24'")
                idle(page,c)
                beam, dust = c.evaluate("c=>[+c.dataset.beam,+c.dataset.dust]")
                assert beam > 0 and dust == 24, (beam, dust)
                daylight_assets = {"dayBeam": beam, "dayDust": dust}
            clock(page,"night")
            open_target(page, "make")
            assert page.url.endswith("#space=make")
            counts = collect(page,c)
            page.evaluate("location.hash = 'cover'")
            page.locator(".room-stage").wait_for(state="detached")
            page.wait_for_function("n=>window.roomResources.length===n && window.roomResources.every(r=>r.lost && r.gl.isContextLost())",arg=cycle+1)
            gpu = page.evaluate("""() => window.roomResources.map(r => ({
                lost:r.lost, signedOff:r.gl.isContextLost(), rendererAfterDispose:JSON.parse(r.canvas.dataset.roomReleased),
                fallbackTextures:r.fallbackTextures.size,
                sceneTextures:[...r.textures].filter(t=>!r.fallbackTextures.has(t)).length,
                sceneBuffers:r.buffers.size
            })).at(-1)""")
            assert gpu["rendererAfterDispose"]["geometries"] == 0 and gpu["sceneTextures"] == gpu["sceneBuffers"] == 0, gpu
            samples.append({"cycle":cycle+1,"mounted":[counts["geometries"],counts["textures"]],**daylight_assets,**gpu})
        assert len({tuple(row["mounted"]) for row in samples}) == 1,samples
        return samples


def comparisons(audit, baseline, raw):
    for width in (1440,390):
        with audit.page(width,base=baseline) as page:
            c = enter_baseline(audit,page,baseline)
            periods=("day","night") if width==1440 else ("night",)
            for name in periods:
                light = page.locator('.spaces-overlay select[aria-label="场景光照"]')
                light.select_option(name)
                idle(page,c)
                c.scroll_into_view_if_needed()
                page.screenshot(path=raw/f"v16-{width}-{name}.png",animations="disabled")
            if width==1440:
                for key in ("make","together"):
                    open_target(page,key)
                    idle(page,c)
                    c.scroll_into_view_if_needed()
                    page.screenshot(path=raw/f"v16-1440-{key}-night.png",animations="disabled")
                    back(page,key)
    from PIL import Image
    for width,tag in ((1440,"day"),(1440,"night"),(1440,"make-night"),(1440,"together-night"),(390,"night")):
        with Image.open(raw/f"v16-{width}-{tag}.png") as a, Image.open(raw/f"scene-{width}-{tag}.png") as b:
            montage(a,b,OUT/f"14.4-{width}-{tag}-V16-V17.jpg",f"{width} px  /  {tag}")


def enter_baseline(audit,page,url):
    audit.goto(page,"spaces",base=url)
    page.locator(".room-stage,.room-launch").first.wait_for()
    if page.locator(".room-launch").is_visible():
        page.locator(".room-launch").click()
    c=page.locator(".room-stage[data-status=ready] canvas")
    c.wait_for()
    page.wait_for_function("Number(document.querySelector('.room-canvas')?.dataset.roomFrames)>0")
    return c


def main(candidate, baseline, raw):
    raw.mkdir(exist_ok=True,parents=True)
    with ExitStack() as stack, sync_playwright() as pw:
        url = serve(stack, candidate)
        previous = serve(stack, baseline)
        audit = Audit(SimpleNamespace(url=url,baseline_url=previous,out=raw))
        audit.browser,engine = launch(pw.chromium,None)
        data={"browser":[engine,audit.browser.version]}
        for width in (1440,390):
            audit.current=f"light-{width}"
            inspect_lights(audit,data,raw,width)
        audit.current="reduced"
        with audit.page(reduced=True) as page:
            c = enter(audit,page)
            point=physical_point(c,"make")
            page.mouse.move(point["x"],point["y"])
            idle(page,c)
            assert all(v==0 for v in json.loads(c.get_attribute("data-room-lift")).values())
            data["reduced"]="six hover offsets remain zero"
        audit.current="five-cycle-release"
        data["resources"]=resource_cycles(audit)
        audit.current="V16-comparison"
        comparisons(audit,previous,raw)
        audit.browser.close()
        data["diagnostics"]={k:audit.report[k] for k in ("warnings","errors","pageErrors","externalRequestLog")}
        assert not any(data["diagnostics"].values()),data["diagnostics"]
    (OUT/"14.4-stage.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist",type=Path,default=ROOT/"site/dist")
    parser.add_argument("--baseline",type=Path,default=ROOT/"回退预览/V16基线")
    parser.add_argument("--raw",type=Path,default=ROOT/"回退预览/14.4/原帧")
    args=parser.parse_args()
    main(args.dist.resolve(),args.baseline.resolve(),args.raw.resolve())
