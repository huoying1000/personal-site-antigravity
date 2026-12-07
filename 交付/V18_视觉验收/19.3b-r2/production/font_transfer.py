from pathlib import Path
import json
from urllib.parse import urlsplit
from collections import Counter
out=Path('交付/V18_视觉验收/19.3b-r2/production')
old=out.parent.parent/'19.3b-r1'
def read(p):return json.loads(p.read_text('utf8'))
def rows(run):
 fonts=[r for r in run['resources'] if urlsplit(r['name']).path.endswith('.woff2')]
 return {'requests':len(fonts),'payloadBytes':sum(r['encodedBodySize'] for r in fonts),'transferBytesWithHeaders':sum(r['transferSize'] for r in fonts),'files':dict(Counter(urlsplit(r['name']).path for r in fonts))}
def report(data):return {k:[rows(r) for r in p['runs']] for k,p in data['g1'].items()}
results=dict(r1=report(read(old/'g1.json')),r2=report(read(out/'g1-final.json')),limitPayloadBytes=60000)
results['passed']=all(r['payloadBytes']<=60000 for batch in results['r2'].values() for r in batch)
(out/'font-transfer.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n','utf8')
print(results['passed'],[(k,[r['payloadBytes'] for r in p]) for k,p in results['r2'].items()])



