"""Pack GLB in place: preserve positions, indices and node transforms. No decoder download."""
import io, json, struct
from pathlib import Path
from PIL import Image
import numpy as np

def pack(path):
    raw=path.read_bytes()
    header=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+header]); source=raw[28+header:]
    views=doc['bufferViews']
    payload=[source[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in views]
    uses={}
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            for role,idx in prim['attributes'].items(): uses[idx]=role
    for idx,role in uses.items():
        a=doc['accessors'][idx]; v=a['bufferView']
        if a['componentType']!=5126 or 'byteStride' in views[v] or a.get('byteOffset',0): continue
        f=np.frombuffer(payload[v],dtype='<f4')
        if role=='NORMAL':
            packed=np.zeros((a['count'],4),dtype='i1')
            packed[:,:3]=np.rint(np.clip(f,-1,1)*127).reshape(-1,3)
            payload[v]=packed.tobytes(); views[v]['byteStride']=4
            a.update(componentType=5120,normalized=True)
        elif role.startswith('TEXCOORD') and f.min()>=0 and f.max()<=1:
            payload[v]=np.rint(f*65535).astype('<u2').tobytes()
            a.update(componentType=5123,normalized=True)
    for im in doc['images']:
        v=im['bufferView']
        with Image.open(io.BytesIO(payload[v])) as pic:
            out=io.BytesIO(); pic.save(out,format='WEBP',quality=95,method=6)
        payload[v]=out.getvalue(); im['mimeType']='image/webp'
    for tex in doc['textures']:
        tex.setdefault('extensions',{})['EXT_texture_webp']={'source':tex.pop('source')}
    for key in ('extensionsUsed','extensionsRequired'):
        doc[key]=sorted(set(doc.get(key,[]))|{'EXT_texture_webp','KHR_mesh_quantization'})
    blob=bytearray()
    offsets={}
    for view,chunk in zip(views,payload):
        if chunk not in offsets:
            blob.extend(bytes(-len(blob)%4))
            offsets[chunk]=len(blob)
            blob.extend(chunk)
        view.update(byteOffset=offsets[chunk],byteLength=len(chunk))
    doc['buffers'][0]['byteLength']=len(blob); blob.extend(bytes(-len(blob)%4))
    head=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode(); head+=b' '*(-len(head)%4)
    body=struct.pack('<I4s',len(head),b'JSON')+head+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    path.write_bytes(struct.pack('<4sII',b'glTF',2,12+len(body))+body)

if __name__=='__main__':
    pack(Path(__file__).resolve().parents[2]/'site/public/v17/room-v17.glb')
