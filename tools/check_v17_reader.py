"""Capture V16 and V17 reading, check paper contrast and follow the book ribbon."""
import argparse
import json
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from playwright.sync_api import sync_playwright

from site_audit import Audit, launch, local_url
from site_audit_routes import shown
from v17_visual_audit import READER_MASK, delta, montage, native_frame

PERIODS = {"predawn":"05:15", "morning":"07:30", "noon":"12:00", "afternoon":"15:30",
           "dusk":"18:15", "night":"21:30", "late_night":"01:30"}

PAPER = """() => {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 1;
  const context = canvas.getContext('2d', {willReadFrequently:true});
  function rgb(backgrounds) {
    context.clearRect(0,0,1,1);
    for (const paint of backgrounds) {
      context.fillStyle=paint;
      context.fillRect(0,0,1,1);
    }
    return Array.from(context.getImageData(0,0,1,1).data).slice(0,3);
  }
  function luminance(rgb) {
    return rgb.map(x=>x/255).reduce((sum,x,i)=>sum+
      [0.2126,0.7152,0.0722][i]*(x<=.04045?x/12.92:((x+.055)/1.055)**2.4),0);
  }
  const panel = document.querySelector('.reader-panel');
  const copy = panel.querySelector('.reader-copy');
  const rows = {};
  const selectors = ['.story-thread','#reader-title','.first-story-question','#reader-body',
    '.story-context > span','.story-context p','.story-map-link','.first-story-target',
    '.related-stories h3','.related-stories button','.related-stories button > span:last-child',
    '.story-state','.close-reader','.close-reader > span','.sound-trigger','.reader-bottom',
    '.reader-bottom > small','.image-caption'];
  for (const selector of selectors) {
    const node = panel.querySelector(selector);
    if (!node) continue;
    const backgrounds=[];
    for(let el=node;el;el=el.parentElement){
      backgrounds.unshift(getComputedStyle(el).backgroundColor);
      if (el===panel) break;
    }
    const fg=getComputedStyle(node).color;
    const background=rgb(backgrounds), foreground=rgb([...backgrounds,fg]);
    const [dark,light]=[luminance(background),luminance(foreground)].sort((a,b)=>a-b);
    rows[selector]={foreground,background,ratio:(light+.05)/(dark+.05)};
  }
  const body=document.querySelector('#reader-body');
  return {period:document.documentElement.dataset.period,colors:rows,
    scrollRange:copy.scrollHeight-copy.clientHeight,overflowX:copy.scrollWidth-copy.clientWidth,
    viewportOverflow:document.documentElement.scrollWidth-innerWidth,
    bodyWidth:body.clientWidth,bodyFontPx:parseFloat(getComputedStyle(body).fontSize),
    activeReaders:document.querySelectorAll('.reader-overlay:not([inert])').length};
}"""


def read(audit, url, story, width, hour, path=None):
    with audit.page(width, base=url, reduced=True) as page:
        session = page.context.new_cdp_session(page)
        session.send("Emulation.setTimezoneOverride", {"timezoneId":"Asia/Shanghai"})
        page.clock.set_fixed_time(datetime.fromisoformat(f"2026-12-05T{PERIODS[hour]}:00+08:00"))
        audit.goto(page, f"story={story}", base=url)
        shown(page, f".reader-panel[data-story-id={story}] #reader-title")
        page.evaluate("document.fonts.ready")
        page.wait_for_function("document.querySelector('.reader-photo-layer img')?.complete")
        report = page.evaluate(PAPER)
        dpr = page.evaluate("devicePixelRatio")
        panel = page.locator(".reader-panel").bounding_box()
        size = page.viewport_size
        if path:
            raw = native_frame(page,path,(int(size['width']*dpr), int(size['height']*dpr)))
            masked = native_frame(page,None,raw.size,READER_MASK)
        else:
            raw = masked = None
        bounds = [max(0,round(panel['x']*dpr)),max(0,round(panel['y']*dpr)),
                  min(int(size['width']*dpr),round((panel['x']+panel['width'])*dpr)),
                  min(int(size['height']*dpr),round((panel['y']+panel['height'])*dpr))]
        if width == 1440 and url == audit.args.url and report['scrollRange'] > 4:
            ribbon = page.locator(".reader-ribbon")
            ribbon.wait_for(state="visible")
            start = ribbon.bounding_box()['height']
            page.locator(".reader-copy").evaluate("e=>e.scrollTop=e.scrollHeight")
            page.wait_for_function("getComputedStyle(document.querySelector('.reader-panel')).getPropertyValue('--reader-depth') === '1'")
            end = ribbon.bounding_box()['height']
            assert end > start + 80, (start,end)
            report['ribbonHeightPx']=[start,end]
        return raw, masked, bounds, report



def clock_while_reading(audit):
    with audit.page(390, reduced=True) as page:
        session = page.context.new_cdp_session(page)
        session.send("Emulation.setTimezoneOverride", {"timezoneId":"Asia/Shanghai"})
        page.clock.set_fixed_time(datetime.fromisoformat("2026-12-05T21:19:00+08:00"))
        audit.goto(page, "story=P110")
        copy = shown(page, ".reader-copy")
        copy.evaluate("e=>e.scrollTop=126")
        inspect = """e=>({scrollTop:e.scrollTop,scrollHeight:e.scrollHeight,clientHeight:e.clientHeight,
          sheet:getComputedStyle(e).backgroundColor, period:document.documentElement.dataset.period})"""
        frames = [copy.evaluate(inspect)]
        for minute in ("21:23", "21:30"):
            page.clock.set_fixed_time(datetime.fromisoformat(f"2026-12-05T{minute}:00+08:00"))
            page.evaluate("window.dispatchEvent(new Event('focus'))")
            frames.append(copy.evaluate(inspect))
        assert len({frame['sheet'] for frame in frames})==3,frames
        for frame in frames:
            assert frame['scrollTop']==126,frames
            assert frame['scrollHeight']==frames[0]['scrollHeight'],frames
            assert frame['clientHeight']==frames[0]['clientHeight'],frames
        return frames


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline-url",required=True,type=local_url)
    p.add_argument("--url",required=True,type=local_url)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--chromium-executable")
    args = p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    audit = Audit(args)
    rows, issues = {}, []
    with sync_playwright() as driver:
        audit.browser, exe = launch(driver.chromium,args.chromium_executable)
        audit.report.update(browser=audit.browser.version,executable=Path(exe).name)
        for story in ("P110","P105"):
            for width in (1440,390):
                for hour in ("afternoon","night"):
                    tag=f"{story}-{width}-{hour}"
                    audit.current=tag
                    candidate=args.out/f"{tag}.png"
                    baseline=args.out/f"{tag}-v16.png"
                    a, x, ba, _=read(audit,args.baseline_url,story,width,hour,baseline)
                    b, y, bb, report=read(audit,args.url,story,width,hour,candidate)
                    bounds=tuple((min if i<2 else max)(u,v) for i,(u,v) in enumerate(zip(ba,bb)))
                    report.update(delta=delta(x.crop(bounds),y.crop(bounds)),
                                  candidateFile=candidate.name, candidateSha256=sha256(candidate.read_bytes()).hexdigest())
                    rows[tag]=report
                    montage(a,b,args.out/f"compare-{tag}.png",
                            f"{story} | {width}px | {PERIODS[hour]} | 1-SSIM {report['delta']['oneMinusSsim']:.1%}")
                    if width==1440 and report['delta']['oneMinusSsim']<.22: issues.append(tag+" V01")
            for hour in PERIODS:
                tag=f"{story}-360-{hour}"
                audit.current=tag
                rows[tag]=read(audit,args.url,story,360,hour)[3]
        audit.current="clock-while-reading"
        audit.report["clockWhileReading"]=clock_while_reading(audit)
        audit.browser.close()
    for tag, report in rows.items():
        threshold = 7 if tag.endswith(("-night","-late_night")) else 4.5
        if report["colors"]["#reader-body"]["ratio"]<threshold:
            issues.append(tag+" body contrast")
        for label,row in report["colors"].items():
            if row["ratio"]<4.5: issues.append(f"{tag} {label} contrast {row['ratio']:.2f}")
        if max(report["overflowX"], report["viewportOverflow"])>0 or report["activeReaders"]!=1:
            issues.append(tag+" layout")
    issues.extend(key for key in ("errors","warnings","pageErrors","externalRequestLog") if audit.report[key])
    audit.report.update(readers=rows, issues=issues, verdict="FIX" if issues else "PASS")
    (args.out/"reader.json").write_text(json.dumps(audit.report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(audit.report["verdict"], issues)
    if issues: raise SystemExit(1)

if __name__=="__main__":
    main()
