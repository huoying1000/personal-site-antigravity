"""Reproduce the 18.3a privacy preflight from the frozen V17 ZIP.
Run from the repository root. Exit 6 means one or more segments were rejected.
"""
import argparse
import gzip
from hashlib import file_digest,sha256
from html.parser import HTMLParser
import json,re
from pathlib import Path
from unicodedata import normalize
from zipfile import ZipFile

ROOT=Path.cwd()
ZIP=ROOT/'版本快照/立体沉浸_V17.zip'
EXPECTED='ab528078fe0e01af131e08635d151fbffbe4d64dd48e2dd8c1546f15493edc4e'
with ZIP.open('rb') as f:
    assert file_digest(f,'sha256').hexdigest()==EXPECTED
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--report", type=Path, help="Optional JSON receipt with hashes and public IDs.")
args = parser.parse_args()
HAN=re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\U00020000-\U0002fa1f]')
LITERAL=re.compile(r""""(?:[^"\\\r\n]|\\[\s\S])*"|'(?:[^'\\\r\n]|\\[\s\S])*'|`(?:[^`\\]|\\[\s\S])*`""")
ESCAPE=re.compile(r'\\(?:u\{([a-fA-F0-9]+)\}|u([a-fA-F0-9]{4})|x([a-fA-F0-9]{2})|([\s\S]))')
BASIC={'n':'\n','r':'\r','t':'\t','f':'\f','b':'\b','v':'\v','0':'\0','\n':'','\r':''}

def clean(s):
    return ' '.join(normalize('NFC',s).split())

def decode_js(s):
    def replace(m):
        cp=next((g for g in m.groups()[:3] if g),None)
        if cp:return chr(int(cp,16))
        return BASIC.get(m[4],m[4])
    v=ESCAPE.sub(replace,s)
    return v.encode('utf-16','surrogatepass').decode('utf-16','replace')

def strings(value):
    if isinstance(value,str):
        yield value
    elif isinstance(value,dict):
        for v in value.values():yield from strings(v)
    elif isinstance(value,list):
        for v in value:yield from strings(v)

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text=[]
        self.skip=None
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.skip=tag
    def handle_endtag(self,tag):
        if self.skip==tag:self.skip=None
    def handle_data(self,data):
        if not self.skip:self.text.append(data)

corpus=set()
short_strings=set()
with ZipFile(ZIP) as zip:
    published_people=json.loads(zip.read('site/dist/people/index.json').decode('utf-8-sig'))['people']
    for name in zip.namelist():
        if not name.startswith('site/dist/'):continue
        suffix=Path(name).suffix
        if suffix not in ('.js','.json','.html','.txt'):continue
        data=zip.read(name).decode('utf-8-sig')
        if suffix=='.json':values=strings(json.loads(data))
        elif suffix=='.js':values=(decode_js(m[0][1:-1]) for m in LITERAL.finditer(data))
        elif suffix=='.html':
            parser=VisibleText()
            parser.feed(data)
            values=parser.text
        else:values=data.splitlines()
        for raw in values:
            s=clean(raw)
            if len(HAN.findall(s))>=2:corpus.add(s)
            elif s:short_strings.add(s)
ordered=sorted(corpus)
raw=(f'# V17 ZIP SHA-256 {EXPECTED} lines={len(ordered)}\n'+'\n'.join(ordered)+'\n').encode('utf8')
compressed=gzip.compress(raw,compresslevel=9,mtime=0)
assert len(compressed)<=1_500_000
def load(rel):
    return json.loads((ROOT/rel).read_text('utf-8-sig'))

content=load('site/src/content.json')
pieces=load('site/src/content-pieces.json')
public=load('site/src/public-content.json')
public_ids={p['id'] for p in public['cards']}
story_ids={r['id'] for r in content['stories']}
people=load('site/public/people/index.json')['people']
assert len(people)==len(published_people)==155
published_index={p['alias']:p for p in published_people}
checks=[]
def check(kind,identifier,row,fields):
    for field in fields:
        value=row.get(field)
        if not isinstance(value,str) or not value:continue
        candidate=clean(value)[:160]
        if not candidate:continue
        ok=candidate in corpus or any(candidate in line for line in ordered)
        proof=dict(kind=kind,id=identifier,field=field,passed=ok,han=len(HAN.findall(candidate)),
                   candidateSha256=sha256(candidate.encode()).hexdigest(),publishedLiteral=candidate in short_strings)
        if kind=='person':
            proof['equalsPublishedPersonField']=published_index[identifier][field]==value
        checks.append(proof)

for row in content['stories']:
    if row['id'] in public_ids:check('story',row['id'],row,('body','label'))
for row in pieces:check('piece',row['piece_id'],row,('one_line','body'))
check('public','intro',public,('intro',))
for row in public['cards']:
    if row['id'] not in story_ids:check('public',row['id'],row,('body',))
for row in people:check('person',row['alias'],row,('label','top','span'))

failures=[v for v in checks if not v['passed']]
from collections import Counter
group=Counter((r['kind'],r['field'],r['han']<2,r.get('equalsPublishedPersonField',False)) for r in failures)
result=dict(stage='18.3a',planningCommit='b942a1063dc15ae74ff946336a921044aff9f7df',stageBase='06fbe09',
            verdict=('CONSTITUTION-CONFLICT' if failures else 'PASS'),clause='§3.4 步7 / §4.3 / S-1.4',
            frozenZipSha256=EXPECTED,corpusLines=len(ordered),corpusCompressedBytes=len(compressed),
            corpusSha256=sha256(compressed).hexdigest(),testedSegments=len(checks),
            failingSegments=len(failures),failures=failures)
if args.report:
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
print('Corpus',len(ordered),len(compressed),'segments',len(checks),'failures',len(failures),flush=True)
print(group,flush=True)
for row in failures[:10]:print(row['kind'],row['id'],row['field'],row['han'],row.get('equalsPublishedPersonField'),flush=True)
if failures:raise SystemExit(6)
