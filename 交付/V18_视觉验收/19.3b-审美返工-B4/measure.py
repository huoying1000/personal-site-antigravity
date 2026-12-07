"""Use the accepted read-only observers and freshly built loopback inventory."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from urllib.parse import quote
from types import SimpleNamespace
import asyncio,json,sys
root=Path.cwd()
out=Path(__file__).resolve().parent
old=out.parent/'19.3b-探测对照'
def save(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n','utf8')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def adapted(name):
    src=(old/name).read_text('utf8')
    return src.replace('19.3b-探测对照','19.3b-审美返工-B4').replace(':4491/',':4494/')
url='http://127.0.0.1:4494/'
site=root/'site/dist'
hashes={p.relative_to(site).as_posix():sha256(p.read_bytes()).hexdigest() for p in site.rglob('*') if p.is_file()}
for k,val in hashes.items():
    assert sha256(urlopen(url+quote(k)).read()).hexdigest()==val,k
digest=sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(hashes.items())).encode()).hexdigest()
save(out/'dist-manifest.json',hashes)
save(out/'builds.json',{'art':dict(sha256=digest,url=url,files=len(hashes))})
# Fixtures are separate from the one warm Chromium used for the 15 formal runs.
s=adapted('fixtures.py')
import subprocess
subprocess.run([sys.executable,'-c',s],check=True)
cal=read(out/'timing-calibration.json')
if not all(v['verdict']=='PASS' for v in cal['scores'].values()):
    sys.exit('Timing calibration FAIL')
src=adapted('formal.py').replace("'r3'","'art'")
closing='  finally:await b.close()'
assert src.count(closing)==1
src=src.replace(closing,'''   scoreSource=adapted('score.py').replace("'r3'","'art'")
   exec(compile(scoreSource,str(old/'score.py'),'exec'),{})
   if read(out/'formal/score.json')['G1']!='PASS':return
   from v18_calibration import g34
   g34.OUT=out
   g2=await gate.measure_g2(b,SimpleNamespace(stage='19.3b-art',url=base_url))
   save(out/'g2.json',g2)
   if g2['calibration']['G2']['verdict']!='PASS':return
   values=await g34.measure(b,base_url)
   save(out/'g34.json',values)
'''+closing)
exec(compile(src,str(old/'formal.py'),'exec'),dict(adapted=adapted,old=old,read=read,base_url=url,SimpleNamespace=SimpleNamespace))

