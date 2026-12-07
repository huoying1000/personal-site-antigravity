import asyncio,sys,os,json
from pathlib import Path
from types import SimpleNamespace
root=Path.cwd();sys.path.insert(0,str(root/'tools'))
from playwright.async_api import async_playwright
from v18_poster_sheet import capture_handoff
out=root/'交付/V18_视觉验收/19.3b-探测对照'
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(executable_path=p.chromium.executable_path,args=['--disable-breakpad','--disable-crash-reporter','--disable-background-networking','--disable-component-update','--enable-gpu'])
  try:await capture_handoff(b,SimpleNamespace(url='http://127.0.0.1:4491/?v18=1',out=out))
  finally:await b.close()
asyncio.run(main())

