"""Cold production Edge requests, effective GPU settings and V17 bundle budgets."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from site_audit import local_url, launch, origin
from check_v17_gate_c2 import fixed_time

CASES = [
    ('predawn', '06:00', 1440), ('morning', '09:00', 390), ('noon', '12:00', 1440),
    ('afternoon', '16:00', 1440), ('dusk', '19:00', 390), ('night', '22:00', 1440),
    ('late_night', '02:00', 390), ('afternoon', '18:00', 1440), ('dusk', '18:10', 1440),
]
INFO = """() => {const c=document.querySelector('.desk-canvas'); const i=c.d2Inspect.info();
 return {version:i.version, clock:i.clock, gpu:i.gpu, shadows:i.shadowPixels,
 motes:(i.atmosphere?.motes ?? 0)+Array.from(document.querySelectorAll('.gallery-life canvas[data-particles]')).reduce((sum,el)=>sum+Number(el.dataset.particles),0), quality:c.closest('.desk-frame').dataset.quality};}"""

def capture_waterfall(page):
    session = page.context.new_cdp_session(page)
    rows = {}
    def request(event):
        url = event['request']['url']
        if urlsplit(url).scheme in ('http','https'):
            rows[event['requestId']] = dict(path=urlsplit(url).path, start=event['timestamp'])
    def response(event):
        row = rows.get(event['requestId'])
        if row is not None:
            res = event['response']
            row.update(status=res['status'], diskCache=res['fromDiskCache'],
                       bytesInFile=int(res['headers'].get('Content-Length', 0)))
    def finished(event):
        row = rows.get(event['requestId'])
        if row is not None:
            row.update(durationMs=round((event['timestamp']-row['start'])*1000,2),
                       transferBytes=event['encodedDataLength'])
    session.on('Network.requestWillBeSent', request)
    session.on('Network.responseReceived', response)
    session.on('Network.loadingFinished', finished)
    session.send('Network.enable')
    return rows

def cold(browser, url, period, time, width, mode):
    with browser.new_context(viewport={'width':width,'height':900 if width==1440 else 844},
                             has_touch=width<500, device_scale_factor=1) as ctx:
        if mode == 'saveData':
            ctx.add_init_script("Object.defineProperty(navigator.connection,'saveData',{get:()=>true})")
        if mode == 'low':
            ctx.add_init_script("localStorage.setItem('v12:desk-quality:1','low')")
        page = ctx.new_page()
        fixed_time(page, time)
        requests, errors, bad = [], [], []
        page.on('request', lambda req: requests.append(req.url))
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
        page.on('response', lambda r: bad.append([r.status,r.url]) if r.status>=400 else None)
        network_rows = capture_waterfall(page)
        page.goto(url)
        page.wait_for_selector('.desk-frame[data-mode="ready"][data-prototype="v17-desk"]')
        page.wait_for_timeout(3400)
        info = page.evaluate(INFO)
        first_start = min(row['start'] for row in network_rows.values())
        waterfall = [dict(path=row['path'], startMs=round((row['start']-first_start)*1000,2),
                          **{k:v for k,v in row.items() if k not in ('path','start')})
                     for row in network_rows.values()]
        paths = [urlsplit(u).path for u in requests]
        def pair(p):
            fit='wide' if width==1440 else 'narrow'
            return {f'/v17/plates/{role}-{p}-{fit}.webp' for role in ('plate','poster')}
        actual = {p for p in paths if '/v17/plates/' in p}
        assert {r['path'] for r in waterfall if '/v17/plates/' in r['path'] and 'transferBytes' in r}==actual
        assert actual==pair(period), (time,actual,pair(period))
        assert info['clock']['first']==info['clock']['second']==period, info
        warm = [p for p in paths if re.search(r'/(ContentLayer|SpacesLayer)-[^/]+\.js$',p)]
        if mode != 'default':
            assert not warm and info['shadows']==1024 and info['motes']==0 and info['quality']=='low', (warm,info)
        else:
            assert info['shadows']==2048, info
            if time=='16:00':
                assert info['motes']>0 and warm, (info,warm)
        switch = None
        if mode=='default' and time=='16:00':
            cut=len(requests)
            page.locator('[data-light-option=night]:visible').first.click()
            page.wait_for_function("document.querySelector('.desk-frame').dataset.profile==='night→night'")
            changed={urlsplit(u).path for u in requests[cut:] if '/v17/plates/' in u}
            assert changed==pair('night'), changed
            page.locator('[data-light-option=afternoon]:visible').first.click()
            page.wait_for_function("document.querySelector('.desk-frame').dataset.profile==='afternoon→afternoon'")
            samples=page.evaluate("document.querySelector('.desk-canvas').d2Inspect.info().study.plateSamples")
            assert [s['clock'] for s in samples]==['afternoon','night'],samples
            switch={'newAssets':sorted(changed),'decodedPeriods':[s['clock'] for s in samples]}
        network=[u for u in requests if urlsplit(u).scheme in ('http','https')]
        external=[u for u in network if origin(u)!=origin(url)]
        audio=[p for p in paths if re.search(r'\.(wav|ogg|mp3|m4a)$',p,re.I)]
        assert not (external or audio or errors or bad),(external,audio,errors,bad)
        return dict(time=time, width=width, mode=mode, period=period, info=info,
                    plates=sorted(actual), idlePanelRequests=warm, switch=switch, waterfall=waterfall,
                    firstVisitAudioRequests=len(audio), externalRequests=len(external), errors=errors)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url',type=local_url,required=True)
    p.add_argument('--dist',type=Path,required=True)
    p.add_argument('--assets',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--browser',type=Path)
    args=p.parse_args()
    chunks={f.name:f.stat().st_size for f in sorted((args.dist/'assets').glob('*.js'))}
    [entry]=[v for k,v in chunks.items() if k.startswith('index-')]
    assert entry<=115000 and max(chunks.values())<420000
    with sync_playwright() as pw:
        browser,exe=launch(pw.chromium,args.browser)
        results=[]
        for period,time,width in CASES:
            results.append(cold(browser,args.url,period,time,width,'default'))
            print(time,'PASS',flush=True)
        for mode in ['low','saveData']:
            results.append(cold(browser,args.url,'afternoon','16:00',1440,mode))
        with browser.new_page(viewport={'width':1440,'height':900}) as room:
            room.goto(args.url+'#spaces')
            room.wait_for_selector('canvas[data-room-asset=v17][data-room-frames]')
        report=dict(browser=exe,version=browser.version,entryBytes=entry,maxChunkBytes=max(chunks.values()),
                    chunks=chunks,assets=json.loads(args.assets.read_text()),coldVisits=results,roomAsset='v17',
                    externalRequests=0,firstVisitAudioRequests=0)
        args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main()
