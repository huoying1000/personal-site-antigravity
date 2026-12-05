"""Build and audit one C-2 stage against the fixed V16 and previous Gate C builds."""
from pathlib import Path
from contextlib import ExitStack
import argparse, json, shutil, subprocess, sys
from types import SimpleNamespace
from playwright.sync_api import sync_playwright
from blender.check_v17_assets import serve
from check_v17_gate_c import inspect_lights, resource_cycles
from check_v17_room_camera import enter, idle
from check_v17_room_stage import ROOT
from site_audit import Audit, launch
from PIL import Image

def run(stage):
    raw=ROOT/'回退预览'/stage/'verified'
    raw.mkdir(exist_ok=True,parents=True)
    published=ROOT/'交付/V17_视觉验收/GateC2'
    published.mkdir(exist_ok=True,parents=True)
    build=subprocess.run(['npm.cmd','run','build'],cwd=ROOT/'site',stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    log=raw/'build.log'; log.write_bytes(build.stdout); build.check_returncode()
    dist=raw/'dist'; shutil.copytree(ROOT/'site/dist',dist,dirs_exist_ok=True)
    # Eliminate stale build members on repeat runs by serving precisely this build.
    expected={p.relative_to(ROOT/'site/dist') for p in (ROOT/'site/dist').rglob('*') if p.is_file()}
    for p in dist.rglob('*'):
        if p.is_file() and p.relative_to(dist) not in expected: p.unlink()
    with ExitStack() as stack:
        url=serve(stack,dist)
        baseline=serve(stack,ROOT/'回退预览/V16基线')
        subprocess.run([sys.executable,'-X','utf8','tools/v17_visual_audit.py','--stage',stage,'--baseline-url',baseline,
            '--candidate-url',url,'--out',str(raw/'audit'),'--routes','--strict-delta','--build-log',str(log)],check=True)
    subprocess.run([sys.executable,'-X','utf8','tools/check_v17_room_camera.py','--dist',str(dist),'--raw',str(raw/'objects'),
                    '--output',str(raw/'objects')],check=True)
    shutil.copy(raw/'objects/14.3-camera.json',published/(stage+'-objects.json'))
    with ExitStack() as stack, sync_playwright() as pw:
        url=serve(stack, dist)
        audit=Audit(SimpleNamespace(url=url,baseline_url=url,out=raw))
        audit.browser,engine=launch(pw.chromium,None)
        data={'browser':[engine,audit.browser.version]}
        for width in (1440,390):
            audit.current=f'lighting-{width}'
            inspect_lights(audit,data,raw,width)
            for period in ('day','night'):
                with Image.open(raw/f'scene-{width}-{period}.png') as im:
                    im.convert('RGB').save(published/f'{stage}-{width}-{period}.jpg',quality=88)
        data['resources']=resource_cycles(audit)
        if stage=='14.6':
            with audit.page(390,reduced=True) as page:
                c=enter(audit,page)
                page.locator('.spaces-overlay select[aria-label="场景光照"]').select_option('day')
                idle(page,c)
                data['reduced']=c.evaluate('c=>[c.dataset.beam,c.dataset.dust]')
                assert data['reduced']==['0','0']
        audit.browser.close()
        data['diagnostics']={k:audit.report[k] for k in ('warnings','errors','pageErrors','externalRequestLog')}
        assert not any(data['diagnostics'].values()),data['diagnostics']
    (published/(stage+'-lighting.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    for p in (raw/'audit').glob('*.json'):
        shutil.copy(p,published/(stage+'-'+p.name))

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('stage',choices=('14.5','14.6'))
    run(ap.parse_args().stage)
