"""Capture the Gate A-2 production frames, clock handoff, and overlay cost."""
import argparse
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
import json
from statistics import median
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from check_v17_assets import ROOT, serve
from check_seven_clocks import TIMES
from site_audit import launch

FRAME=".desk-frame"
SCENE=FRAME+"[data-mode=ready]"
INIT="""() => {
  window.firstDesk = null;
  new MutationObserver(() => {
    const scene=document.querySelector('.desk-frame[data-mode=ready]');
    if(scene && window.firstDesk===null)window.firstDesk=performance.now();
  }).observe(document,{subtree:true,attributes:true,attributeFilter:['data-mode']});
  window.lcp=0;
  new PerformanceObserver(list=>{ window.lcp=list.getEntries().at(-1).startTime; })
    .observe({type:'largest-contentful-paint',buffered:true});
}"""

def fixed(page,time):
    page.clock.set_fixed_time(datetime.fromisoformat(f'2026-06-15T{time}:00+08:00'))

def setup(browser,width,height,time,**kw):
    page=browser.new_page(viewport=dict(width=width,height=height),timezone_id='Asia/Shanghai',
        has_touch=width<500,**kw)
    page.add_init_script('('+INIT+')()')
    fixed(page,time)
    return page

def network_monitor(page):
    cdp=page.context.new_cdp_session(page)
    cdp.send('Network.enable')
    cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
    records={}
    def response(event):
        url=event['response']['url']
        if urlsplit(url).hostname=='127.0.0.1':
            records[event['requestId']]=dict(path=urlsplit(url).path,status=event['response']['status'])
    def finished(event):
        if row:=records.get(event['requestId']):
            row['bytes']=event['encodedDataLength']
    cdp.on('Network.responseReceived',response)
    cdp.on('Network.loadingFinished',finished)
    return records

def performance_row(page,records):
    clock=page.evaluate("() => ({lcp:window.lcp,firstDesk:window.firstDesk})")
    requested=list(records.values())
    return dict(**clock,transferred=sum(row.get('bytes',0) for row in requested),requested=requested)

def stage_metrics(page):
    return page.locator('.desk-canvas').evaluate('c=>c.d2Inspect.info()')

def order_by_time(browser,url,out):
    page=setup(browser,1440,900,'11:40')
    page.goto(url)
    page.locator(SCENE).wait_for()
    rows=[]
    for time,mix in [('11:40',0),('11:45',.15625),('11:50',.5),('11:55',.84375),('12:00',0),('12:20',0)]:
        fixed(page,time)
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        expect='noon' if time>='12:00' else 'morning'
        page.wait_for_function("""([hour,weight,minute])=>{
          const c=document.querySelector('.desk-canvas')?.d2Inspect?.info().clock;
          return c?.first===hour && c?.mix===weight && c?.minute===minute;
        }""",arg=[expect,mix,int(time[:2])*60+int(time[3:])])
        page.wait_for_timeout(525)
        source=stage_metrics(page)['clock']
        if time=='11:40':
            assert source['preload']=='noon'
        if 0<mix<1:
            assert source['second']=='noon'
        page.screenshot(path=out/f'flow-{time.replace(":","")}.png')
        rows.append(dict(time=time,clock=source,theme=page.locator('meta[name=theme-color]').get_attribute('content')))
    # Trigger the minute boundary through the store's timer, using a controlled clock.
    page.close()
    page=setup(browser,390,844,'11:59')
    page.clock.install(time=datetime.fromisoformat('2026-06-15T11:59:47+08:00'))
    page.goto(url)
    page.locator(SCENE).wait_for()
    page.clock.fast_forward(16000)
    page.locator(FRAME+'[data-poster-minute="720"]').wait_for()
    page.wait_for_function("document.querySelector('.desk-canvas').d2Inspect.info().clock.first==='noon'")
    page.close()
    page=setup(browser,1440,900,'15:30')
    page.goto(url)
    page.locator(SCENE).wait_for()
    page.evaluate("""() => {
      window.clockSamples=[];
      const frame=document.querySelector('.desk-frame');
      new MutationObserver(()=>{
        const c=document.querySelector('.desk-canvas')?.d2Inspect?.info().clock;
        if(c)window.clockSamples.push({at:performance.now(),...c});
      }).observe(frame,{attributes:true,attributeFilter:['data-frame-count']});
    }""")
    page.get_by_role('radio',name='晚上').click()
    page.wait_for_function("document.querySelector('.desk-canvas').d2Inspect.info().clock.first==='night'")
    fade=page.evaluate('window.clockSamples')
    intermediate=[sample for sample in fade if sample['first']=='afternoon' and sample['second']=='night' and 0<sample['mix']<1]
    assert len(intermediate)>1,fade
    page.close()
    return dict(automatic=rows,manualFade=fade)

def ambient_cost(page):
    return page.evaluate("""async () => {
      const samples=[];
      let from=performance.now();
      for(let n=0;n<65;n++){
        const now=await new Promise(requestAnimationFrame);
        if(n>3)samples.push(now-from);
        from=now;
      }
      return samples;
    }""")

def main(args):
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    rows=[];timings=[]
    with ExitStack() as stack,sync_playwright() as pw:
        url=serve(stack,args.dist)
        before=serve(stack,args.baseline)
        browser,exe=launch(pw.chromium,None)
        if args.network_only:
            target=out/'gallery.json'
            saved=json.loads(target.read_text(encoding='utf8'))
            for row in saved['frames']:
                width,height=row['size']
                for key,location in [('candidate',url),('baseline',before)]:
                    p=setup(browser,width,height,TIMES[row['period']])
                    network=network_monitor(p)
                    p.goto(location)
                    p.locator(SCENE).wait_for()
                    p.wait_for_timeout(575)
                    row[key]=performance_row(p,network)
                    assert row[key]['transferred']>10000
                    if key=='candidate':
                        assert all('/v17/plates/' not in req['path'] or '-'+row['period']+'-' in req['path']
                            for req in row[key]['requested'])
                    p.close()
            target.write_text(json.dumps(saved,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
            return
        for width,height in [(1440,900),(390,844)]:
            for key,time in TIMES.items():
                boot=setup(browser,width,height,time)
                boot.route('**/assets/index-*.js',lambda route: route.abort())
                boot.goto(url)
                assert boot.locator('html').get_attribute('data-period')==key
                theme=boot.locator('meta[name=theme-color]').get_attribute('content')
                boot.close()
                page=setup(browser,width,height,time)
                network=network_monitor(page)
                page.goto(url)
                page.locator(SCENE).wait_for()
                page.locator(f'[data-life={key}]').wait_for()
                assert page.locator(f'[data-v17-poster={key}]').count()==1
                assert stage_metrics(page)['clock']['first']==key
                assert theme==page.locator('meta[name=theme-color]').get_attribute('content')
                page.wait_for_timeout(450)
                page.screenshot(path=out/f'{width}-{key}.png')
                shipped=performance_row(page,network)
                h=stage_metrics(page)
                old=setup(browser,width,height,time)
                old_network=network_monitor(old)
                old.goto(before)
                old.locator(SCENE).wait_for()
                old.wait_for_timeout(450)
                baseline=performance_row(old,old_network)
                assert all('/v17/plates/' not in r['path'] or '-'+key+'-' in r['path'] for r in shipped['requested'])
                if width==1440 or key in ('afternoon','night'):
                    old.screenshot(path=out/f'{width}-{key}-before.png')
                old.close()
                rows.append(dict(size=[width,height],period=key,theme=theme,candidate=shipped,baseline=baseline,gpu=h['gpu']))
                if key in ('afternoon','morning','predawn'):
                    kind={'afternoon':'leaf','morning':'dust','predawn':'steam'}[key]
                    layer=page.locator('.gallery-'+kind)
                    for index,ms in enumerate([500,2750,5500]):
                        if kind=='leaf':
                            layer.evaluate('(e,ms)=>e.getAnimations({subtree:true}).forEach(a=>{a.pause();a.currentTime=ms})',ms)
                        else:
                            page.wait_for_timeout(550)
                        page.locator(FRAME).screenshot(path=out/f'life-{width}-{kind}-{index}.png')
                page.close()
            for enabled in (True,False):
                p=setup(browser,width,height,'07:30')
                p.goto(url+('' if enabled else '?atmosphere=off'))
                p.locator(SCENE).wait_for()
                if enabled:p.locator('[data-life=morning]').wait_for()
                cdp=p.context.new_cdp_session(p)
                cdp.send('Performance.enable')
                def metrics():return {m['name']:m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
                intervals=[]
                a=metrics()
                for _ in range(3):intervals.extend(ambient_cost(p))
                b=metrics()
                durations={name:(b[name]-a[name])*1000/len(intervals) for name in ('TaskDuration','ScriptDuration','LayoutDuration')}
                timings.append(dict(width=width,ambient=enabled,medianRafIntervalMs=median(intervals),perFrameMainThreadMs=durations,intervals=intervals))
                p.close()
        flow=order_by_time(browser,url,out)
        page=setup(browser,390,844,'07:30')
        page.goto(url)
        page.locator('[data-life=morning]').wait_for()
        page.evaluate("""() => {
          Object.defineProperty(document,'hidden',{configurable:true,value:true});
          document.dispatchEvent(new Event('visibilitychange'));
        }""")
        page.locator('.gallery-life').wait_for(state='detached')
        page.close()
        for fault in ('reduced','no-webgl'):
            p=setup(browser,390,844,'07:30',reduced_motion='reduce' if fault=='reduced' else 'no-preference')
            if fault=='no-webgl':
                p.add_init_script("""(() => {
                  const real=HTMLCanvasElement.prototype.getContext;
                  HTMLCanvasElement.prototype.getContext=function(type,...args){
                    return type.startsWith('webgl')?null:real.call(this,type,...args);
                  };
                })()""")
            p.goto(url)
            p.locator('img[data-v17-poster=morning]').evaluate('e=>e.decode()')
            p.locator(FRAME+'[data-mode='+('poster' if fault=='reduced' else 'fallback')+']').wait_for()
            assert not p.locator('.gallery-life').count()
            p.get_by_role('button',name='读这页，打开故事先把问题问清楚').click()
            p.locator('#reader-body').wait_for()
            p.close()
        version=browser.version
        browser.close()
    (out/'gallery.json').write_text(json.dumps(dict(browser=version,executable=Path(exe).name,
         frames=rows,timeFlow=flow,overlayCost=timings,minuteTimer='PASS',hidden='PASS',reducedAndFallback='PASS'),
         ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dist',type=Path,default=ROOT/'site/dist')
    p.add_argument('--baseline',type=Path,default=ROOT/'回退预览/12.4/GateA候选')
    p.add_argument('--network-only',action='store_true')
    p.add_argument('--out',type=Path,default=ROOT/'回退预览/12.8/gallery')
    main(p.parse_args())
