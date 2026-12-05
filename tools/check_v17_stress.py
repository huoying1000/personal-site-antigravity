"""Exercise V17's local production build in Edge and record release evidence."""
import argparse
import json
import re
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from check_v17_gate_c import CONTEXT_LOG
from check_v17_gate_c2 import fixed_time, text_contrast
from check_v17_gate_d2 import open_folder, INK
from check_v17_secondary import SCREENS, ready as secondary
from site_audit import Audit, launch, local_url, origin

EDGE = Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
CANVASES = {
    'desk': '.desk-frame[data-mode=ready][data-prototype=v17-desk] .desk-canvas',
    'room': '.room-stage[data-status=ready] canvas[data-room-asset=v17][data-room-frames]',
    'map': '.relationship-map[data-map-status=ready] canvas[data-map-frames]',
    'book': '.book-preview[open] [data-book-status=ready] canvas[data-book-resources]',
}
PROBE = CONTEXT_LOG.replace(
    "!this.classList.contains('room-canvas')",
    "!this.matches('.desk-canvas,.room-canvas,.map-canvas,.book-preview-canvas')",
)
NO_WEBGL = """{
const get = HTMLCanvasElement.prototype.getContext;
HTMLCanvasElement.prototype.getContext = function(type,...args) {
  return type.includes('webgl') ? null : get.call(this,type,...args);
};
}"""
NO_STORAGE = """for (const name of ['localStorage','sessionStorage'])
 Object.defineProperty(window,name,{get(){throw new DOMException('Storage blocked','SecurityError')}})"""
LINKS = [
    ('story=P110', '#reader-title', '先把问题问清楚'),
    ('story=P105', '#reader-title', ''),
    ('space=make', '.spaces-space-head h3', '动手'),
    ('space=兴趣', '.spaces-overlay', ''),
    ('spaces', '.spaces-overlay', ''),
    ('/people/人物052', '.person-page h3', '人物052'),
    ('/content', '.content-row-main', ''),
    ('/?ask=1', '[data-ask-launch]', ''),
    ('map/person/052', '.map-header h4', '人物052'),
    ('fragments', '.fragments-header', ''),
    ('invalid-xxx', 'main', ''),
]

def navigate(page, base, fragment):
    if page.url.startswith(base):
        page.evaluate('(hash)=>location.hash=hash', fragment)
    else:
        page.goto(base+'#'+fragment, wait_until='domcontentloaded')

def open_room(page):
    page.locator('.room-stage,.room-launch').first.wait_for()
    launch_button = page.locator('.room-launch')
    if launch_button.is_visible():
        launch_button.click()

def enter(page, base, scene):
    navigate(page, base, {'desk':'cover','room':'spaces','map':'map/person/052','book':'fragments'}[scene])
    if scene == 'room':
        open_room(page)
    if scene == 'book':
        page.locator('.book-preview-trigger').click()
    canvas = page.locator(CANVASES[scene])
    canvas.wait_for(timeout=20000)
    # The map adds surface textures after the preview starts drawing.
    if scene == 'map':
        expect(canvas).to_have_attribute('data-map-pbr','v13-pbr',timeout=10000)
        page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))")
    return canvas

@contextmanager
def session(browser, base, *, width=1440, clock='16:00', init=None, faults=None):
    with browser.new_page(viewport={'width':width,'height':900 if width==1440 else 844},
                          has_touch=width==390) as page:
        if init:
            page.add_init_script(init)
        fixed_time(page,clock)
        log = dict(consoleErrors=[], pageErrors=[], injectedHttpDiagnostics=[],
                   contextWarnings=[], externalRequests=[], injectedResponses=[])
        if faults:
            def fail(route):
                path = urlsplit(route.request.url).path
                status = faults(path)
                if status:
                    log['injectedResponses'].append(dict(path=path,status=status))
                    route.fulfill(status=status,body='Unavailable in acceptance test')
                else:
                    route.continue_()
            page.route('**/*',fail)
        page.on('pageerror',lambda error:log['pageErrors'].append(str(error)))
        page.on('request',lambda request:log['externalRequests'].append(request.url)
                if urlsplit(request.url).scheme in ('http','https') and origin(request.url)!=origin(base) else None)
        def console(msg):
            row = dict(text=msg.text,path=urlsplit(msg.location.get('url','')).path)
            if 'Too many active WebGL contexts' in msg.text:
                log['contextWarnings'].append(row)
            if msg.type == 'error':
                expected = any(item['path']==row['path'] and str(item['status']) in msg.text
                               for item in log['injectedResponses'])
                log['injectedHttpDiagnostics' if expected else 'consoleErrors'].append(row)
        page.on('console',console)
        yield page,log
        assert not (log['pageErrors'] or log['consoleErrors'] or log['externalRequests'] or log['contextWarnings']),log

def stress(browser,base):
    with session(browser,base,init=PROBE) as (page,log):
        rows = []
        memory_expression = """c=> c.d2Inspect?.info().memory ?? (c.dataset.bookResources ?
        JSON.parse(c.dataset.bookResources) : {
          geometries:+(c.dataset.roomGeometries ?? c.dataset.mapGpuGeometries),
          textures:+(c.dataset.roomTextures ?? c.dataset.mapGpuTextures)
        })"""
        for i in range(10):
            recorded = []
            for scene in CANVASES:
                canvas = enter(page,base,scene)
                # Wait for the daylight shafts and dust buffers to be in use.
                if scene=='room':
                    page.wait_for_function("document.querySelector('.room-canvas')?.dataset.dust==='24'")
                mounted = canvas.evaluate(memory_expression)
                assert all(isinstance(mounted[k],int) and mounted[k]>0 for k in ('geometries','textures')),mounted
                page.wait_for_function("window.roomResources.filter(r=>!r.gl.isContextLost()).length===1")
                recorded.append(dict(scene=scene,mounted=mounted))
            rows.append(dict(round=i+1,scenes=recorded))
            print('GPU round',i+1,[s['mounted'] for s in recorded],flush=True)
        enter(page,base,'desk')
        page.wait_for_function("window.roomResources.length===41 && window.roomResources.slice(0,40).every(r=>r.lost && r.gl.isContextLost())")
        stay = page.evaluate("window.roomResources.filter(r=>!r.gl.isContextLost()).map(r=>r.canvas.className)")
        assert stay==['desk-canvas'],stay
        released = page.evaluate("""()=>window.roomResources.slice(0,40).map(r=>({
          canvas:r.canvas.className, lost:r.lost && r.gl.isContextLost(),
          buffers:r.buffers.size, textures:[...r.textures].filter(t=>!r.fallbackTextures.has(t)).length,
          renderer:JSON.parse(r.canvas.dataset.deskReleased ?? r.canvas.dataset.roomReleased ??
                    r.canvas.dataset.mapReleased ?? r.canvas.dataset.bookReleased ?? 'null')
        }))""")
        expected_names = ['desk-canvas','room-canvas','map-canvas','book-preview-canvas']
        for i,row in enumerate(rows):
            batch = released[i*4:i*4+4]
            assert [item['canvas'] for item in batch]==expected_names,batch
            for sample,item in zip(row['scenes'],batch):
                sample['released']=item
                assert item['lost'] and item['buffers']==item['textures']==0, (i,sample)
                assert item['renderer']['geometries']==0, (i,sample)
        for row in rows[2:]:
            assert [s['mounted'] for s in row['scenes']]==[s['mounted'] for s in rows[1]['scenes']],row
        return dict(rounds=rows, returnedHome=True, liveAtEnd=stay,**log)

def check_faults(browser,base):
    results = {}
    with session(browser,base,init=NO_WEBGL) as (page,log):
        navigate(page,base,'cover')
        expect(page.locator('.desk-frame[data-mode=fallback] picture')).to_be_visible(timeout=15000)
        page.locator('[data-desk-entry=story]').click()
        expect(page.locator('#reader-body')).to_be_visible()
        navigate(page,base,'spaces')
        open_room(page)
        expect(page.locator('.room-portrait')).to_be_visible()
        page.locator('[data-room-hotspot=make]').click()
        expect(page.locator('[data-room-reader]')).to_contain_text('动手')
        navigate(page,base,'map/person/052')
        expect(page.locator('.map-fallback')).to_contain_text('浏览列表')
        page.locator('[data-map-toggle]').click()
        expect(page.locator('.relationship-map[data-map-status=list] [data-map-item]').first).to_be_visible()
        navigate(page,base,'fragments')
        page.locator('.book-preview-trigger').click()
        expect(page.locator('[data-book-status=webgl-error]')).to_be_visible()
        page.locator('.book-preview-motion').click()
        expect(page.locator('#reader-body')).to_be_visible()
        results['webgl']=dict(fallbacks=['desk','room','map','book'],**log)

    with session(browser,base,faults=lambda p:500 if re.fullmatch(r'/v17/(desk|room)-v17\.glb',p) else None) as (page,log):
        navigate(page,base,'cover')
        expect(page.locator('.desk-frame[data-prototype=v14-d2][data-mode=ready]')).to_be_visible(timeout=20000)
        navigate(page,base,'spaces')
        open_room(page)
        expect(page.locator('.room-stage[data-status=ready] canvas[data-room-asset=c2]')).to_be_visible(timeout=20000)
        assert {r['path'] for r in log['injectedResponses']}=={'/v17/desk-v17.glb','/v17/room-v17.glb'},log
        results['models']=dict(fallbacks=['v14/desk.glb','room-c2.glb'],**log)

    with session(browser,base,faults=lambda p:404 if p.endswith('/card-P105.svg') or re.search(r'\.(mp3|wav)$',p) else None) as (page,log):
        navigate(page,base,'story=P105')
        expect(page.locator('.reader-panel .photo-fallback')).to_be_visible()
        expect(page.locator('#reader-body')).to_be_visible()
        page.locator('.reader-panel .sound-trigger').click()
        expect(page.locator('.reader-panel [data-audio-effects-status=error]')).to_be_visible()
        expect(page.locator('.reader-panel [data-audio-music-status=error]')).to_be_visible()
        expect(page.locator('[role=alert]:visible')).to_have_count(0)
        assert len({r['path'] for r in log['injectedResponses'] if re.search(r'\.(mp3|wav)$',r['path'])})==6,log
        results['media']=dict(audioFiles=6, imageFallback=True,**log)

    with session(browser,base,init=NO_STORAGE) as (page,log):
        navigate(page,base,'cover')
        page.locator('[data-light-option=night]:visible').first.click()
        expect(page.locator('html')).to_have_attribute('data-period','night')
        page.locator('[data-desk-entry=story]').click()
        expect(page.locator('#reader-body')).to_be_visible()
        navigate(page,base,'spaces')
        open_room(page)
        expect(page.locator(CANVASES['room'])).to_be_visible()
        page.get_by_role('button',name='关闭 3D').click()
        expect(page.locator('.room-launch')).to_be_visible()
        navigate(page,base,'cover')
        expect(page.locator('html')).to_have_attribute('data-period','night')
        results['storage']=dict(inMemoryClock=True, firstEntry=True, closeRoom=True,**log)

    with session(browser,base,width=390) as (page,log):
        cases = {}
        for fragment,selector,copy in LINKS:
            page.goto(base+'#'+fragment,wait_until='domcontentloaded')
            target=page.locator(selector).first
            print('deep link',fragment,flush=True)
            expect(target).to_be_visible(timeout=8000)
            if copy:
                expect(target).to_contain_text(copy)
            assert target.inner_text().strip(),fragment
            cases[fragment]={'url':page.url,'selector':selector}
        results['links']=dict(cases=cases,**log)
    return results

def tab_to(page, selector, limit=96):
    target = page.locator(selector).first
    target.wait_for()
    for _ in range(limit):
        if target.evaluate("e=>e===document.activeElement && e.matches(':focus-visible')"):
            return target
        page.keyboard.press('Tab')
    raise AssertionError((selector,page.evaluate('document.activeElement.outerHTML.slice(0,300)')))

def inspect_names(page):
    snapshot = page.locator('body').aria_snapshot()
    buttons = re.findall(r'^\s*- button(?=\s|:|$)(.*)$',snapshot,re.M)
    unnamed = [row for row in buttons if not row.lstrip().startswith('"')]
    return dict(buttons=len(buttons),unlabeledButtons=len(unnamed),unnamed=unnamed)

def focus_routes(page,base):
    navigate(page,base,'cover')
    tab_to(page,'.cover-search')
    page.keyboard.press('Control+k')
    expect(page.locator('.search-panel input')).to_be_focused()
    page.keyboard.insert_text('人物052')
    expect(page.locator('.search-panel mark').first).to_be_visible()
    page.keyboard.press('ArrowDown')
    expect(page.locator('.search-group button').first).to_be_focused()
    page.keyboard.press('Escape')
    expect(page.locator('.cover-search')).to_be_focused()
    story = tab_to(page,'[data-desk-entry=story]')
    page.keyboard.press('Enter')
    expect(page.locator('#reader-body')).to_be_visible(timeout=12000)
    page.keyboard.press('Escape')
    expect(story).to_be_focused(timeout=10000)
    navigate(page,base,'fragments')
    trigger = tab_to(page,'.book-preview-trigger')
    page.keyboard.press('Enter')
    expect(page.locator('[data-book-status=ready]')).to_be_visible(timeout=20000)
    page.keyboard.press('Escape')
    expect(trigger).to_be_focused()
    tab_to(page,'.fragments-header nav button:last-child')
    page.keyboard.press('Enter')
    origin = tab_to(page,'.story-index [data-story-id=P105]')
    page.keyboard.press('Enter')
    expect(page.locator('#reader-body')).to_be_visible()
    page.keyboard.press('Escape')
    expect(origin).to_be_focused()
    return dict(search=True,P110=True,book=True,P105=True)

def mobile_keys(page,base):
    page.goto(base+'#spaces')
    clock=tab_to(page,'.spaces-head .room-hours-trigger')
    page.keyboard.press('Enter')
    expect(page.locator('.spaces-head .room-hours [role=radio][aria-checked=true]')).to_be_focused()
    page.keyboard.press('End')
    expect(page.locator('html')).to_have_attribute('data-period','late_night')
    page.keyboard.press('Escape')
    expect(clock).to_be_focused()
    opener=tab_to(page,'.room-launch')
    page.keyboard.press('Enter')
    expect(page.locator('[data-room-hotspot=now]')).to_be_focused()
    target=tab_to(page,'[data-room-hotspot=make]')
    page.keyboard.press('Enter')
    expect(page.locator('[data-room-reader]')).to_be_focused(timeout=12000)
    page.keyboard.press('Escape')
    expect(target).to_be_focused(timeout=12000)
    tab_to(page,'.room-tools button:last-child')
    page.keyboard.press('Enter')
    expect(opener).to_be_focused()

    page.goto(base+'#map/person/052')
    tab_to(page,'[data-map-toggle]')
    page.keyboard.press('Enter')
    expect(page.locator('[data-map-status=list]')).to_be_visible()
    card=tab_to(page,'[data-map-item]')
    page.keyboard.press('Enter')
    expect(page.locator('#map-reader-title')).to_be_focused()
    page.keyboard.press('Escape')
    expect(card).to_be_focused()
    return dict(clock=True, roomDrawer=True, roomClose=True, mapList=True)


def access_samples(page,base,audit):
    from check_v17_gate_c2 import HEADER, FOLIO
    groups={}
    def sample(name, selector):
        ink=text_contrast(page,selector)
        assert ink,(name,selector)
        groups[name]=dict(samples=ink,minimum=min(r['ratio'] for r in ink),**inspect_names(page))
        print('sample',name,[(r['text'][:24],round(r['ratio'],2)) for r in ink if r['ratio']<4.5],flush=True)
    navigate(page,base,'cover')
    expect(page.locator(CANVASES['desk'])).to_be_visible(timeout=20000)
    sample('desk','.desk-top :is(.cover-search,.desk-signed,summary),.desk-entry-title,.desk-entry-meta,.desk-colophon a,.desk-home .gallery-hours-options button')
    page.locator('.a2-settings summary').click()
    sample('settings','.a2-settings-panel :is(label,.sound-trigger),.a2-settings summary')
    page.goto(base+'#story=P110')
    page.locator('#reader-title').wait_for()
    page.wait_for_timeout(850)
    sample('reader','#reader-title,#reader-body,.story-thread,.first-story-question,.close-reader,.reader-top .sound-trigger')
    navigate(page,base,'spaces')
    open_room(page)
    expect(page.locator(CANVASES['room'])).to_be_visible()
    sample('room',HEADER)
    page.locator('[data-room-hotspot=make]').click()
    page.locator('.room-paper-drawer').wait_for()
    page.wait_for_timeout(850)
    sample('roomDrawer',FOLIO)
    page.goto(base+'#map/person/052')
    enter(page,base,'map')
    sample('map','.map-header :is(h4,p,button),.map-current-strip strong')
    folder=open_folder(page,'052')
    folder.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
    sample('archive',INK)
    navigate(page,base,'fragments')
    page.locator('.scatter-stage').wait_for()
    sample('fragments','.fragments-header :is(button,h1,p,span:not([aria-hidden])),.scatter-stage :is(.fragment-caption span,.fragment-caption small,.sticker strong,.sticker small),.fragments-footer button')
    if page.locator('.atlas-node').first.is_visible():
        sample('atlas','.atlas-node .atlas-node-label,.astrolabe-rose span,.atlas-footer button,.astrolabe-index summary,.astrolabe-panel .signature :is(h1,p)')
    enter(page,base,'book')
    sample('book','.book-preview :is(h2,h3,p,button):visible')
    for name in SCREENS:
        page.goto('about:blank')
        secondary(audit,page,name,1440)
        page.wait_for_timeout(375)
        sample(name,SCREENS[name])
    return groups

def accessibility(browser,base):
    from types import SimpleNamespace
    audit=Audit(SimpleNamespace(out=Path('.'),url=base,baseline_url=base))
    days={}
    for clock in ('16:00','22:00'):
        with session(browser,base,clock=clock) as (page,log):
            days[clock]=access_samples(page,base,audit)
            print(clock,[(k,round(v['minimum'],2),v['unlabeledButtons']) for k,v in days[clock].items()],flush=True)
    with session(browser,base) as (page,log):
        keyboard=focus_routes(page,base)
    with session(browser,base,width=390) as (page,log):
        keyboard.update(mobile_keys(page,base))
    minimum=min(group['minimum'] for day in days.values() for group in day.values())
    unnamed=sum(group['unlabeledButtons'] for day in days.values() for group in day.values())
    assert minimum>=4.5 and unnamed==0,(minimum,unnamed)
    return dict(dayNight=days,keyboard=keyboard,minimumContrast=minimum,unlabeledButtons=unnamed,passed=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',type=local_url,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--browser',type=Path,default=EDGE)
    parser.add_argument('--only', choices=['gpu','faults','a11y'])
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser, executable = launch(pw.chromium,args.browser)
        report = dict(url=args.url,browser=str(executable),version=browser.version)
        for name,check in [('gpu',stress),('faults',check_faults),('a11y',accessibility)]:
            if args.only is None or args.only==name:
                report[name]=check(browser,args.url)
                print(name,'PASS',flush=True)
        args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main()
