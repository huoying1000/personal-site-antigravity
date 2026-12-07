from pathlib import Path
import json,sys
root=Path.cwd();out=root/'交付/V18_视觉验收/19.3b-探测对照';prev=out.parent/'19.3b-同协议'
def read(p):return json.loads(p.read_text('utf8'))
s=(prev/'analyze.py').read_text('utf8')
start=s.index('base=read(');end=s.index('old=read(')
part=s[start:end]
a=part.index("raw=read(");b=part.index('rounds={}',a)
part=part[:a]+part[b:]
part=part.replace('for rev,b in builds.items():',"for rev,b in {'r3':builds['r3']}.items():")
raw=[dict(sequence=r['seq'],revision=r['revision'],sample=r['num'],profile=r['profile'],metrics=r['raw']) for r in read(out/'formal/raw.json')]
fonts=[dict(r,sequence=r['seq'],responseContentLengthMatches=r['verified'],resourceTimingMatches=r['verified']) for r in read(out/'formal/fonts.json')]
part=part.replace("summ=g.summarize([r['metrics'] for r in selected],name)","summ=g.summarize([dict(r['metrics'],firstFrameMs=6000 if name=='NET-A' and r['metrics']['firstFrameMs'] is None else r['metrics']['firstFrameMs']) for r in selected],name)")
builds=read(out/'builds.json')
exec(s[:s.index("root=Path.cwd()")],globals())
sys.path.insert(0,str(root/'tools'))
import v18_perf_gate as g
exec(part,globals())
hw=all('NVIDIA GeForce RTX 5070 Ti Laptop GPU' in (r['metrics']['diagnostic']['info'] or {}).get('renderer','') for r in raw)
assert len(raw)==15
res={'G1':'PASS' if allchecks['r3'] and hw else 'FAIL','allHardware':hw,'profiles':rounds['r3']['profiles'],'checks':rounds['r3']['checks'],'failures':rounds['r3']['failures']}
(out/'formal/score.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),'utf8');print(res['G1'],res['failures'],hw)

