"""Small linear scalar WebPs. Identical mask planes are addressed once for all periods."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageFilter
from pack_gallery import CACHE, OUT

def pack():
    profiles=json.loads(Path(__file__).with_name('gallery-lights.json').read_text())
    dest=OUT.parent/'masks'
    dest.mkdir(exist_ok=True)
    manifest={}
    seen={}
    for fit in ('wide','narrow'):
        manifest[fit]={}
        for period in profiles:
            channels={}
            for channel in ('depth','curtain_mask','cup_mask','sunbeam_mask','leaf_shadow_mask'):
                stem=channel+'-'+period if channel in ('sunbeam_mask','leaf_shadow_mask') else channel
                with Image.open(CACHE/'gallery-masks'/f'{stem}-{fit}.pgm') as source:
                    im=source.filter(ImageFilter.GaussianBlur(.85)) if channel.endswith('shadow_mask') else source.copy()
                key=(fit,hashlib.sha256(im.tobytes()).hexdigest())
                if key not in seen:
                    seen[key]=f'{stem}-{fit}.webp'
                    im.save(dest/seen[key],'WEBP',lossless=True,method=5)
                channels[channel]=seen[key]
            manifest[fit][period]=channels
    (dest/'index.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':pack()
