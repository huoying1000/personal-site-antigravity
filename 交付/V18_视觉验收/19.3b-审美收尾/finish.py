import json,hashlib,re,sys
from pathlib import Path
from PIL import Image
from collections import Counter
o=Path(__file__).resolve().parent;b=o.parent/'19.3b-审美返工-B4';base=o.parent/'19.3b-探测对照';pairs=Path('交付/V18_接力/19.3b_对照/审美收尾')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(n,v):(o/n).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n','utf8')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m0=read(base/'metrics.json');disk=read(o/'budget.json');build=read(o/'verified.json');score=read(o/'visual-score.json');snap=read(o/'snapshot.json')
g2=read(o/'g2.json');g34=read(o/'g34.json');gpu=read(o/'gpu.json');tr=read(o/'transition.json');cal=read(o/'contrast-calibration.json')
ref=read(o.parent/'19.3b-审美返工/candidate-changes.json')['files']; e=read(b/'encoding.json')
for r in e['four']:ref['site/public/v18/poster/'+r['name']+'.webp']=r['final']['sha256']
ref['site/public/v18/poster/posters.v1.json']=read(b/'dist-manifest.json')['v18/poster/posters.v1.json']
assert all(h(Path(k))==v for k,v in ref.items())
assert len(list((o/'3d').glob('*.png')))==14
gallery=read(o/'thumbnail-sources.json')['sources'];assert len(gallery)==9 and all(h(Path(r['source']))==r['sha256'] for r in gallery)
assert Image.open(pairs/'first-screen-sheet.webp').width==1536
# Static inherited volume-one evidence applies only to unchanged asset families.
# Missing browser regression evidence remains absent under the stage checker.
m={k:m0[k] for k in ('aigc','curated','ephemera','inheritedVolumeOneEvidence','cost','outbound')}
originalDist=read(base/'r3-manifest.json')
currentDist=read(b/'dist-manifest.json')
assetKeys={k for k in set(originalDist)|set(currentDist) if k.startswith(('v18/curated/','v18/aigc/'))}
assert assetKeys and all(originalDist.get(k)==currentDist.get(k) for k in assetKeys)
m['identicalCuratedOrAigcFiles']=len(assetKeys)
pack=next(json.loads(t) for t in (b/'build.log').read_text('utf-8-sig').splitlines() if t.startswith('{') and '"mode":"check"' in t)
pack.update(checkExit=pack['exit'],idempotent=all(pack[k]==0 for k in ('added','updated','deleted')),corpusBytes=m0['packSync']['corpusBytes'],maxFontSliceBytes=max(p.stat().st_size for p in Path('site/public/fonts').rglob('*.woff2')))
m.update(stage='19.3b-r5',disk=disk['disk'],distLedger=disk['distLedger'],packSync=pack,protected160='160/160',build=dict(errors=0,chunkWarnings=0,base='./',**{k:build[k] for k in ('sha256','files')}),tests=dict(passed=22,skipped=0,failed=0),packTests=dict(passed=18,failed=0,skipped=0),routes=None,G1='无候选新数据；FCP 校准依作者裁定结束',formerFCPCalibration=dict(goodMediansMs=[116,32],differenceMs=84,allowedMs=20,original='FAIL',candidateSamples=0),G2=g2['calibration']['G2']['verdict'],G3=g34['calibration']['G3']['verdict'],G4=g34['calibration']['G4']['verdict'],renderer=gpu['renderer'],visual=score,failedThreshold='390 px 两时段 3D 入口文字对比度 < 4.5',snapshot=snap['sha256'],stageFiles=[],status='FAIL')
sys.path.insert(0,str(Path('tools').resolve()))
import v18_gate_check as gate
rows=gate.evaluate(m['stage'],m,read(gate.THRESHOLDS)['items'])+gate.calibration_rows(m['stage'],m)
(o/'static-gate.md').write_text('# 通用静态门禁\n\n'+gate.render(m['stage'],rows),'utf8')
m['static']=dict(Counter(r[-1] for r in rows));m['staticGaps']=[r[1] for r in rows if r[-1].startswith('FAIL')];save('metrics.json',m)
save('staging.json',dict(approvedToStage=[],newProductChangesThisTask=[],preservedLocalProductFiles=sorted(ref),reason='本候选非 FCP 红线未过，停止于 H-2，等待作者裁定。'))
save('calibration.json',dict(G2=g2['calibration']['G2'],G3G4=g34['calibration'],contrast=cal,FCP=m['formerFCPCalibration']))
print(m['static'],m['staticGaps']);print([(k,v['minimum']) for k,v in read(o/'3d-contrast.json').items() if v['minimum']<4.5])

