"""Preserve this H-2 candidate locally, without promoting a stage snapshot."""
import hashlib,json,os,subprocess,zipfile
from pathlib import Path
root=Path.cwd();out=Path(__file__).resolve().parent;b4=out.parent/'19.3b-审美返工-B4'
def h(b):return hashlib.sha256(b).hexdigest()
dist=json.loads((b4/'dist-manifest.json').read_text('utf8'))
delta=subprocess.check_output(['git','diff','--name-only','-z','HEAD','--','site','tools']).decode().strip('\0').split('\0')
files={'site/dist/'+k:v for k,v in dist.items()}
files.update({k:h(Path(k).read_bytes()) for k in delta})
path=Path(os.environ['TMP'])/'19.3b-art-close/V18_19.3b_H2_390-contrast.zip'
with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for k in sorted(files):z.write(root/k,k)
with zipfile.ZipFile(path) as z:
    assert len(z.namelist())==len(files) and all(h(z.read(k))==v for k,v in files.items())
receipt=dict(kind='本机 H-2 取证快照',baseHead=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),path=str(path),sha256=h(path.read_bytes()),bytes=path.stat().st_size,distFiles=len(dist),sourceDelta={k:files[k] for k in sorted(delta)},verifiedMembers=len(files),distSHA256=json.loads((out/'verified.json').read_text('utf8'))['sha256'])
(out/'snapshot.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n','utf8')

