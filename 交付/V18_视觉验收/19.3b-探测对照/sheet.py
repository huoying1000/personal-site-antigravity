from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import hashlib,json
out=Path('交付/V18_视觉验收/19.3b-探测对照');root=Path('交付/V18_接力/19.3b_对照/r3')
ref=json.loads(Path('交付/V18_视觉验收/19.3b-r3/comparisons.json').read_text('utf8'))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18);title=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26)
sheet=Image.new('RGB',(1536,1600),'#eee9df');d=ImageDraw.Draw(sheet)
d.text((17,9),'19.3b-r3　同一时段首屏对照　｜　每组左侧为候选，右侧为 R1 原型',font=title,fill='#292722')
periods=[('late_night','深夜'),('predawn','黎明前'),('morning','清晨'),('noon','正午'),('afternoon','午后'),('dusk','黄昏'),('night','夜晚')]
rows=[]
for i,(p,label) in enumerate(periods+[('afternoon','午后'),('night','夜晚')]):
 w=1440 if i<7 else 390;k=f'{w}-{p}.webp';src=root/k
 h=hashlib.sha256(src.read_bytes()).hexdigest();assert h==ref[k]['candidateSHA256']
 if i<7:x=16+(i%2)*760;y=55+(i//2)*273
 else:x=16+(i-7)*760;y=1152
 im=Image.open(src).convert('RGB');im.thumbnail((744,242 if i<7 else 410),Image.Resampling.LANCZOS)
 d.text((x,y),f'{label}　{w} px',font=font,fill='#292722')
 sheet.paste(im,(x+(744-im.width)//2,y+27));rows.append(dict(source=str(src),sha256=h,position=[x+(744-im.width)//2,y+27],size=im.size))
sheet.save(out/'R1-九图缩略总图.webp',quality=91,method=4)
(out/'thumbnail-sources.json').write_text(json.dumps({'size':sheet.size,'sources':rows},ensure_ascii=False,indent=2),'utf8')

