"""Loopback evidence for Gate B."""
import argparse
import json
import sys
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urljoin
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from site_audit import Audit, launch
from site_audit_routes import shown
sys.path.insert(0,str(Path(__file__).parent/'blender'))
from check_v17_assets import serve

def prints(audit,out):
    result={}
    for width in (1440,390):
        with audit.page(width,reduced=True) as page:
            audit.goto(page,"story=P105")
            shown(page,".reader-photo-layer img").evaluate("img=>img.decode()")
            page.screenshot(path=out/f"print-{width}.png")
        with audit.page(width,reduced=True,fault="image") as page:
            image=urljoin(audit.args.url,"images/illustrations/card-P105.svg")
            page.audit_image_url=image
            page.route(image,lambda route:route.fulfill(status=404,body=""))
            audit.goto(page,"story=P105")
            shown(page,".reader-photo-layer .photo-fallback")
            assert shown(page,"#reader-body").inner_text()
            page.screenshot(path=out/f"ex-libris-{width}.png")
        with audit.page(width) as page:
            audit.goto(page,"/content")
            slot=page.locator(".slot-image[data-mount] img").first
            slot.scroll_into_view_if_needed()
            slot.evaluate("img=>img.decode()")
            result[width]={"alt":slot.get_attribute("alt"),"mount":slot.evaluate("e=>e.parentElement.dataset.mount"),
                           "overflow":page.evaluate("document.documentElement.scrollWidth-innerWidth")}
            assert result[width]['overflow']==0,result
            if width==1440:
                slot.hover()
                page.screenshot(path=out/"slot-mounted.png")
    with Image.open(out/"print-1440.png") as before,Image.open(out/"ex-libris-1440.png") as after:
        before.thumbnail((860,600))
        after.thumbnail((860,600))
        overview=Image.new('RGB',(before.width+after.width,before.height+32),'#2b2119')
        overview.paste(before,(0,32))
        overview.paste(after,(before.width,32))
        draw=ImageDraw.Draw(overview)
        draw.text((12,9),"Mounted print",fill='#fff0d2')
        draw.text((before.width+12,9),"Letterpress fallback / injected 404",fill='#fff0d2')
        overview.save(out/"13_3_slots_and_letterpress.png")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('13.3','13.4'))
    p.add_argument('dist',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with ExitStack() as stack, sync_playwright() as pw:
        url=serve(stack,args.dist.resolve())
        audit=Audit(SimpleNamespace(url=url,baseline_url=None,out=args.out))
        audit.browser,exe=launch(pw.chromium,None)
        audit.report.update(browser=audit.browser.version,executable=Path(exe).name)
        audit.report['prints']=prints(audit,args.out)
        audit.browser.close()
    assert not any(audit.report[name] for name in ('errors','warnings','pageErrors','externalRequestLog')),audit.report
    (args.out/'targeted.json').write_text(json.dumps(audit.report,ensure_ascii=False,indent=2)+"\n",encoding='utf8')
    print('PASS')

if __name__=='__main__':
    main()
