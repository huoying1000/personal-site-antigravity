"""Check the approved P110 texture bytes, UV correspondence and hinge transform in both binary glTF files."""
import hashlib
import json
import struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
def describe(path):
    content=path.read_bytes()
    n=struct.unpack_from('<I',content,12)[0]
    g=json.loads(content[20:20+n])
    binary=content[28+n:]
    nodes={o['name']:o for o in g['nodes']}
    def view(index):
        v=g['bufferViews'][index]
        off=v.get('byteOffset',0)
        return binary[off:off+v['byteLength']]
    def values(idx,fmt):
        a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
        buf=view(a['bufferView'])
        return [struct.unpack_from('<'+fmt,buf,a.get('byteOffset',0)+i*v.get('byteStride',struct.calcsize('<'+fmt))) for i in range(a['count'])]
    prim=g['meshes'][nodes['P110_Print']['mesh']]['primitives'][0]
    material=g['materials'][prim['material']]
    tex=material['pbrMetallicRoughness']['baseColorTexture']
    im=g['images'][g['textures'][tex['index']]['source']]
    xyz=values(prim['attributes']['POSITION'],'fff')
    uv=values(prim['attributes']['TEXCOORD_'+str(tex.get('texCoord',0))],'ff')
    samples=sorted(set(tuple(round(c,5) for c in (*p,*t)) for p,t in zip(xyz,uv)))
    return dict(image=hashlib.sha256(view(im['bufferView'])).hexdigest(),uvSamples=samples,
                hingeTranslation=nodes['P110_Card_Hinge']['translation'],
                pivotTranslation=nodes['Book_Pivot'].get('translation',[0,0,0]),mime=im['mimeType'])
old=describe(ROOT/'site/public/v14/desk.glb')
new=describe(ROOT/'site/public/v17/desk-v17.glb')
assert old['image']==new['image'] and old['uvSamples']==new['uvSamples']
assert all(abs(a-b)<.000001 for k in ('hingeTranslation','pivotTranslation') for a,b in zip(old[k],new[k]))
out={'source':'site/public/v14/desk.glb (approved public P110 print)','old':old,'new':new}
(ROOT/'交付/V17_视觉验收/11.3_插画与UV.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
print('Approved image and local UV-position pairs verified',new['image'])
