"""Check structural identity against Gate C, walk all six mechanisms and their hit boxes."""
from pathlib import Path
import io,json,struct,subprocess
from PIL import Image
import numpy as np
from check_v17_room_asset import check_model

ROOT=Path(__file__).resolve().parents[1]
ASSET='site/public/v17/room-v17.glb'
NODES={'now':('Calendar_Pivot','Now_Hit'),'interest':('Screen_Cloth','Interest_Hit'),
       'thought':('Notebook_Spine','Thought_Hit'),'make':('Drawer_Travel','Make_Hit'),
       'together':('Board_Left_Hinge','Together_Hit'),'unfinished':('Small_Drawer_Travel','Unfinished_Hit')}

def read(raw):
    length=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+length]),raw[28+length:]

def compare(old,new):
    def nodes(d): return {n['name']:n for n in d['nodes']}
    def bounds(d,n):
        prim=d['meshes'][n['mesh']]['primitives']
        positions=[d['accessors'][p['attributes']['POSITION']] for p in prim]
        return np.stack([np.min([p['min'] for p in positions],axis=0),np.max([p['max'] for p in positions],axis=0)])
    def parents(d): return {d['nodes'][i]['name']:n['name'] for n in d['nodes'] for i in n.get('children',[])}
    a,b=nodes(old),nodes(new)
    pa,pb=parents(old),parents(new)
    assert a.keys()<=b.keys()
    for name in a:
        assert pa.get(name)==pb.get(name)
    result={}
    for key,(pivot,hit) in NODES.items():
        error=0
        for name in [pivot,hit]:
            while name:
                for prop,default in [('translation',[0]*3),('rotation',[0,0,0,1]),('scale',[1]*3)]:
                    left=np.array(a[name].get(prop,default)); right=np.array(b[name].get(prop,default))
                    if prop=='rotation' and left@right<0: right=-right
                    error=max(error,float(np.max(np.abs(left-right))))
                name=pa.get(name)
        delta=float(np.max(np.abs(bounds(old,a[hit])-bounds(new,b[hit]))))
        assert error<1e-6 and delta<1e-6
        result[key]={'pivot':pivot,'hit':hit,'maxLocalTransformDelta':error,'maxHitBoxDeltaMetres':delta}
    return result

if __name__=='__main__':
    path=ROOT/ASSET; raw=path.read_bytes()
    old,_=read(subprocess.check_output(['git','-C',str(ROOT),'show','b7b6bbe:'+ASSET]))
    new,blob=read(raw)
    record=check_model(path); record['mechanisms']=compare(old,new)
    record['images']=[]
    for im in new['images']:
        v=new['bufferViews'][im['bufferView']]; start=v['byteOffset']
        encoded=blob[start:start+v['byteLength']]
        with Image.open(io.BytesIO(encoded)) as pic:
            assert max(pic.size)<=1024
            record['images'].append({'name':im['name'],'size':list(pic.size),'format':pic.format,'bytes':len(encoded)})
    bindings=[m['occlusionTexture'] for m in new['materials'] if 'occlusionTexture'in m]
    assert bindings and all(b['strength']==.74 and b['texCoord']==1 for b in bindings)
    record.update(aoMaterials=len(bindings),aoStrength=.74,baseline='b7b6bbe')
    p=ROOT/'交付/V17_视觉验收/GateC2/14.5-asset.json'
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
