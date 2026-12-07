from pathlib import Path
import asyncio
p=Path('交付/V18_视觉验收/19.3b-同协议/protocol.py')
ns={'__name__':'protocol_calibration'};exec(compile(p.read_text('utf8').split('asyncio.run(main())')[0],str(p),'exec'),ns)
gate=ns['gate'];out=Path('交付/V18_视觉验收/19.3b-探测对照');ns['args']=[x for x in ns['args'] if x not in ['--use-angle=swiftshader','--enable-unsafe-swiftshader']]+['--enable-gpu']
async def main():
 async with ns['async_playwright']() as pw:
  exe=pw.chromium.executable_path
  browser=await pw.chromium.launch(executable_path=exe,args=ns['args'])
  try:
   meta=await ns['session_meta'](browser,exe)
   c=await browser.new_context(service_workers='block');pg=await c.new_page();await pg.goto('about:blank');await c.close()
   groups={}
   for k,fixture in [('good1','good'),('good2','good'),('poster','poster'),('long','long')]:
    rows=[await gate.sample(browser,'http://127.0.0.1:4491/', 'NET-A',fixture=fixture) for _ in range(5)]
    groups[k]={'runs':rows,'summary':gate.summarize(rows,'NET-A')};print(k,flush=True)
   scores=gate.timing_calibration([groups[key]['summary'] for key in ['good1','good2']],{'posterMs':groups['poster']['summary']['posterMs'],'longTasks':groups['long']['summary']['longTasks']})
   ns['save'](out/'timing-calibration.json',dict(meta=meta,groups=groups,scores=scores))
   print({k:v['verdict'] for k,v in scores.items()},flush=True)
  finally:await browser.close()
asyncio.run(main())

