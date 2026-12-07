from pathlib import Path
p=Path('交付/V18_视觉验收/19.3b-探测对照/sheet.py')
s=p.read_text('utf8').replace('19.3b-探测对照','19.3b-审美收尾').replace('19.3b_对照/r3','19.3b_对照/审美收尾').replace('19.3b-r3　','19.3b 审美收尾　')
s='\n'.join(line for line in s.splitlines() if not line.startswith('ref=json.'))
s=s.replace(";assert h==ref[k]['candidateSHA256']","").replace("out/'R1-九图缩略总图.webp'","root/'first-screen-sheet.webp'")
exec(compile(s,str(p),'exec'))

