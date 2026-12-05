"""14.1 production-room compatibility test. Loopback substitutes exactly one asset URL.
--serve 4339 opens the same lab for local viewing. Production still uses room-c2.
"""
import argparse
from contextlib import ExitStack
from datetime import datetime
from functools import partial
from hashlib import sha256
from http.server import ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
from threading import Thread
from types import SimpleNamespace
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright
from blender.check_v17_assets import QuietFiles, serve
from site_audit import Audit, launch
from v17_visual_audit import contrast, structure_delta

ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'交付/V17_视觉验收/GateC'
RAW=ROOT/'回退预览/14.1/浏览器'
OLD=ROOT/'site/src/scene/assets/room-c2.glb'
REL='v17/room-v17.glb'
ACTIONS={'now':('roomCalendarAngle',0,-2.56),'interest':('roomCloth',.11,1),
         'thought':('roomNotebookAngle',0,2.98),'make':('roomDrawer',0,.229),
         'together':('roomBoardAngle',0,-2.71),'unfinished':('roomSmallDrawer',.024,.119)}


def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def check_model(path):
    def glb(file):
        data=file.read_bytes()
        assert data[:4]==b'glTF' and struct.unpack_from('<I',data,8)[0]==len(data)
        return json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    a,b=glb(OLD),glb(path)
    old={n['name']:n for n in a['nodes']}
    new={n['name']:n for n in b['nodes']}
    assert len(new)==len(b['nodes']) and old.keys()<=new.keys()
    max_error=0
    def parents(doc):
        return {doc['nodes'][c]['name']:n['name'] for n in doc['nodes'] for c in n.get('children',[])}
    before,after=parents(a),parents(b)
    assert all(before.get(name)==after.get(name) for name in old),'parents'
    for name,node in old.items():
        for k,default in [('translation',[0]*3),('scale',[1]*3),('rotation',[0,0,0,1])]:
            left,right=node.get(k,default),new[name].get(k,default)
            # q and -q describe the same orientation.
            if k=='rotation' and sum(x*y for x,y in zip(left,right))<0:
                right=[-x for x in right]
            err=max(abs(x-y) for x,y in zip(left,right))
            assert err<1e-6,(name,k,err)
            max_error=max(err,max_error)
    assert 0 < path.stat().st_size < 2600000 and not any('uri' in i for i in b['images'])
    return dict(sourceBytes=OLD.stat().st_size,bytes=path.stat().st_size,sha256=sha256(path.read_bytes()).hexdigest(),
                sourceSha256=sha256(OLD.read_bytes()).hexdigest(),originalNodes=len(old),nodes=len(new),
                sameOriginalParents=True,maxOriginalLocalComponentDifference=max_error,
                materialCount=len(b['materials']),embeddedImages=[i['name'] for i in b['images']])


def lab_server(dist,port):
    old,=list((dist/'assets').glob('room-c2-*.glb'))
    class Lab(QuietFiles):
        def do_GET(self):
            if urlsplit(self.path).path=='/assets/'+old.name:
                self.send_response(302)
                self.send_header('Location','/'+REL)
                self.send_header('Cache-Control','no-store')
                self.end_headers()
            else:
                super().do_GET()
    return ThreadingHTTPServer(('127.0.0.1',port),partial(Lab,directory=str(dist)))


def physical_point(canvas,key):
    """Look near the old landmark using the actual existing room pick handler."""
    canvas.scroll_into_view_if_needed()
    return canvas.evaluate("""(c,key) => {
      const r=c.getBoundingClientRect();
      const [u,v]=c.dataset['room'+key[0].toUpperCase()+key.slice(1)].split(',').map(Number);
      for (let radius=0;radius<0.16;radius+=0.012) {
        for (let i=0;i<(radius?16:1);i++) {
          const x=(u+radius*Math.cos(i*Math.PI/8))*r.width;
          const y=v*r.height+radius*r.width*Math.sin(i*Math.PI/8);
          if(x<1||y<1||x>=r.width||y>=r.height) continue;
          c.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerType:'mouse',clientX:r.left+x,clientY:r.top+y}));
          if(c.dataset.hit===key) return {x:r.left+x,y:r.top+y,offsetCssPx:radius*r.width};
        }
      }
      return null;
    }""",key)


def probe(audit,base,width,clock,variant):
    with audit.page(width,base=base) as page:
        page.context.new_cdp_session(page).send('Emulation.setTimezoneOverride',{'timezoneId':'Asia/Shanghai'})
        page.clock.set_fixed_time(datetime.fromisoformat('2026-06-15T'+clock+':00+08:00'))
        responses=[]
        page.on('response',lambda r: responses.append([urlsplit(r.url).path,r.status]) if '.glb' in r.url else None)
        audit.goto(page,'spaces',base=base)
        page.locator('.room-launch, .room-stage').first.wait_for()
        if page.locator('.room-launch').is_visible():
            page.locator('.room-launch').click()
        page.locator('.room-stage[data-status=ready]').wait_for()
        canvas=page.locator('.room-canvas')
        page.wait_for_function("Number(document.querySelector('.room-canvas')?.dataset.roomFrames)>0")
        name=f'{variant}-{width}-{clock.replace(":","")}'
        canvas.screenshot(path=RAW/(name+'.png'))
        result=dict(responses=responses,renderer=canvas.get_attribute('data-room-renderer'),
                    buffer=canvas.evaluate('e=>[e.width,e.height]'),calls=canvas.get_attribute('data-room-calls'),
                    triangles=canvas.get_attribute('data-room-triangles'),ends={})
        if variant=='v17':
            assert ['/'+REL,200] in responses,responses
            for key,(meter,closed,opened) in ACTIONS.items():
                btn=page.locator('[data-room-hotspot="'+key+'"]')
                print(variant,width,clock,key,flush=True)
                before=float(canvas.evaluate('(c,k)=>c.dataset[k]',meter))
                assert abs(before-closed)<.0001
                if clock=='15:30':
                    point=physical_point(canvas,key)
                    assert point,('physical hit missing',width,key)
                    (page.touchscreen.tap if width==390 else page.mouse.click)(point['x'],point['y'])
                    result.setdefault('physicalHits',{})[key]=point
                else:
                    btn.tap() if width==390 else btn.click()
                page.locator('.room-stage[data-phase=reading]').wait_for()
                after=float(canvas.evaluate('(c,k)=>c.dataset[k]',meter))
                assert abs(after-opened)<.0001,(key,after)
                if key in ('make','interest'):
                    canvas.screenshot(path=RAW/(name+'-'+key+'.png'))
                page.locator(".room-caption").get_by_role("button", name="← 回到全景", exact=True).click()
                page.locator('.room-stage[data-phase=overview]').wait_for()
                page.wait_for_function("k=>document.activeElement.dataset.roomHotspot===k",arg=key)
                back=float(canvas.evaluate('(c,k)=>c.dataset[k]',meter))
                assert abs(back-closed)<.0001
                result['ends'][key]=[before,after,back]
        return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dist',type=Path,default=ROOT/'site/dist')
    parser.add_argument('--serve',type=int)
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    server=lab_server(args.dist,args.serve or 0)
    if args.serve:
        print(f'http://127.0.0.1:{server.server_port}/#spaces',flush=True)
        server.serve_forever()
        return
    RAW.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    result={'asset':check_model(args.dist/REL),'samples':{},'comparison':{}}
    with ExitStack() as stack:
        Thread(target=server.serve_forever,daemon=True).start()
        stack.callback(server.server_close)
        stack.callback(server.shutdown)
        lab=f'http://127.0.0.1:{server.server_port}/'
        production=serve(stack,args.dist)
        base=serve(stack,ROOT/'回退预览/V16基线')
        if args.audit:
            subprocess.run([sys.executable,'-X','utf8','tools/v17_visual_audit.py','--stage','14.1',
                            '--baseline-url',base,'--candidate-url',lab,'--routes','--out',str(RAW/'audit'),
                            '--build-log',str(QA/'14.1-build.log')],check=True)
        audit=Audit(SimpleNamespace(out=RAW,url=lab,baseline_url=production))
        with sync_playwright() as p:
            audit.browser,_=launch(p.chromium,None)
            result['browser']=audit.browser.version
            for width in (1440,390):
                for clock in ('15:30','22:00'):
                    suffix=f'{width}-{clock.replace(":","")}'
                    for tag,url in [('c2',production),('v17',lab)]:
                        result['samples'][tag+'-'+suffix]=probe(audit,url,width,clock,tag)
                    with Image.open(RAW/('c2-'+suffix+'.png')) as left, Image.open(RAW/('v17-'+suffix+'.png')) as right:
                        result['comparison'][suffix]=dict(oneMinusSSIM=structure_delta(left,right),contrast=contrast(right))
                        montage=Image.new('RGB',(left.width+right.width,left.height))
                        montage.paste(left,(0,0))
                        montage.paste(right,(left.width,0))
                        montage.save(QA/('14.1-room-'+suffix+'.jpg'),quality=90)
            audit.browser.close()
        result['diagnostics']={k:audit.report[k] for k in ('errors','warnings','externalRequestLog','pageErrors')}
        write(QA/'14.1-model-and-browser.json',result)
        assert not any(result['diagnostics'].values()),result['diagnostics']
        print(result['comparison'],flush=True)


if __name__=='__main__':
    main()
