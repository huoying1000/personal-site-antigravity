from pathlib import Path
import numpy as np
from PIL import Image
from record import save
e=Path('交付/V18_视觉验收/19.3b-r3')
r3=Path('交付/V18_接力/19.3b_对照/r3')
r2=e/'controls/r2-same-capture/pairs'
rows={}
for path in sorted(r2.glob('*.webp')):
 a=np.asarray(Image.open(path).convert('RGB'),dtype=np.int16);b=np.asarray(Image.open(r3/path.name).convert('RGB'),dtype=np.int16)
 diff=np.abs(a-b)
 w=int(path.name.split('-')[0])
 rows[path.name]={'sameDimensions':a.shape==b.shape,'allPixelsEqual':not diff.any(),'candidateMeanAbsoluteRGB':float(diff[33:,:w].mean()),'candidatePixelsAnyChannelOver20':int((diff[33:,:w].max(axis=2)>20).sum()),'totalCandidatePixels':int(diff[33:,:w].shape[0]*w)}
assert len(rows)==9
save(e/'controls/same-capture-pixels.json',rows)
print(rows)

