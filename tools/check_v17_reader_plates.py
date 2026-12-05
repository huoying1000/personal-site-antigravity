"""Observe selected assets under a fresh cache and verify the reader clock at both sizes."""
import json
from pathlib import Path
from contextlib import ExitStack
import sys
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
from site_audit import launch
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools/blender'))
from check_v17_assets import serve

def main():
    dest=root/'交付/V17_视觉验收/GateB2'
    periods=json.loads((dest/'reader-rig.json').read_text(encoding='utf8'))['profiles']
    rows=[]
    sheet=Image.new('RGB',(1000,7*184),'#282421')
    draw=ImageDraw.Draw(sheet)
    with ExitStack() as stack,sync_playwright() as pw:
        url=serve(stack,root/'site/dist')
        browser,_=launch(pw.chromium,None)
        for width in [1440,390]:
            for j,period in enumerate(periods):
                ctx=browser.new_context(viewport={'width':width,'height':900 if width==1440 else 844},reduced_motion='reduce')
                page=ctx.new_page()
                paths=[]
                page.on('response',lambda res:paths.append(res.url) if 'reader-plates/' in res.url else None)
                page.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{period}')")
                page.goto(url)
                page.locator('[data-desk-entry=story]').wait_for()
                assert not paths,paths
                page.locator('[data-desk-entry=story]').click()
                page.locator('.reader-copy').wait_for()
                page.wait_for_function("performance.getEntriesByType('resource').some(x=>x.name.includes('reader-plates/'))")
                page.wait_for_timeout(210)
                names=[x.split('/')[-1] for x in paths]
                assert names==[period+('-rim' if width==390 else '')+'.webp'],names
                assert page.locator('.reader-overlay').evaluate("(el)=>getComputedStyle(el,'::before').backgroundImage").find(names[0])>=0
                path=root/'回退预览/13.5'/f'reader-{width}-{period}.png'
                page.screenshot(path=path)
                with Image.open(path) as img:
                    img.thumbnail((385,177))
                    sheet.paste(img,(10 if width==1440 else 340,j*184))
                if width==1440:
                    with Image.open(root/'site/public/v17/reader-plates'/names[0]) as img:
                        img.thumbnail((330,177))
                        sheet.paste(img,(465,j*184))
                    draw.text((805,j*184+60),period,fill='#eee4cc')
                rows.append(dict(width=width,period=period,selected=names,firstScreenRequests=0))
                ctx.close()
        browser.close()
    sheet.save(dest/'13_5_reader_plates.jpg',quality=92)
    (dest/'reader-requests.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
