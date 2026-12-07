from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from fontTools.ttLib import TTFont
import json
from record import save
f=Path('site/public/fonts');ev=Path('交付/V18_视觉验收/19.3b-r3')
scope=json.loads(Path('tools/fonts/font-scopes.json').read_text('utf8'))
idx=json.loads((f/'index.v1.json').read_text('utf8'))
old=json.load(urlopen('http://127.0.0.1:4490/fonts/index.v1.json'))
new=json.load(urlopen('http://127.0.0.1:4491/fonts/index.v1.json'))
assert idx==new
same={}
for name in ['F1-400','F6-400','F4-400i']:
 file=new['faces'][name]['firstScreen']['path']
 h=lambda u:sha256(urlopen(u+'fonts/'+file).read()).hexdigest()
 a=h('http://127.0.0.1:4490/');b=h('http://127.0.0.1:4491/')
 assert a==b==sha256((f/file).read_bytes()).hexdigest()
 same[file]=b
def cps(path):
 import subprocess
 cmd="const f=require('fontkit').openSync(process.argv[1]);console.log(JSON.stringify(f.characterSet))"
 return set(json.loads(subprocess.check_output(['node','-e',cmd,str((f/path).resolve())],cwd='site',text=True,encoding='utf8')))
first=cps(new['faces']['F1-400']['firstScreen']['path'])
reader=cps('F1-400/F1-400-reader.woff2')
text=next(it['readerText'] for it in scope['firstScreen'] if 'readerText' in it)
assert set(map(ord,text))<=first|reader
import re
css=(f/'F1-400.css').read_text('utf8');urls=re.findall(r'url\(["\']?([^)"\']+)',css)
assert len(urls)==len(set(urls))
old_css=urlopen('http://127.0.0.1:4490/fonts/F1-400.css').read().decode('utf8')
old_urls=re.findall(r'url\(["\']?([^)"\']+)',old_css)
from collections import Counter
save(ev/'controls/font-assets.json',dict(firstScreenSHA256=same,paperGlyphCoverage=text,firstGlyphs=len(first),readerGlyphs=len(reader),readerBytes=(f/'F1-400/F1-400-reader.woff2').stat().st_size,r2Declarations=dict(Counter(old_urls)),r3Declarations=dict(Counter(urls))))

