"""Sample new surfaces against the original moving mechanisms (Blender, metres)."""
from itertools import combinations
from pathlib import Path
import json
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
import struct
actions={
    'now': [('Calendar_Pivot','rotation_euler',0,0,-2.56)],
    'interest':[('Screen_Cloth','scale',2,.11,1),('Screen_Hem','location',2,-.302*.11,-.302),('Screen_Roll','rotation_euler',0,-.99,-9)],
    'thought':[('Notebook_Spine','rotation_euler',1,0,-2.98)],
    'make':[('Drawer_Travel','location',1,0,-.229)],
    'together':[('Board_Left_Hinge','rotation_euler',2,0,-2.71),('Board_Right_Hinge','rotation_euler',2,0,2.71)],
    'unfinished':[('Small_Drawer_Travel','location',1,-.024,-.119)]
}
raw=(ROOT/'site/src/scene/assets/room-c2.glb').read_bytes()
original={n['name'] for n in json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['nodes']}
moving={node for items in actions.values() for node,*_ in items}
def owner(o):
    while o:
        if o.name in moving:
            return o.name
        o=o.parent
    return None

def sweep():
    objects=bpy.data.objects
    graph=bpy.context.evaluated_depsgraph_get()
    surfaces={}
    for o in bpy.context.scene.objects:
        if o.type not in ('MESH','CURVE'):
            continue
        ev=o.evaluated_get(graph)
        m=ev.to_mesh()
        verts=[v.co.copy() for v in m.vertices]
        faces=[tuple(p.vertices) for p in m.polygons]
        if verts and faces:
            surfaces[o.name]=(verts,faces,owner(o))
        ev.to_mesh_clear()

    # Intersections where a ring, pole or hinge intentionally attaches to its mating part
    # must be identified from the raw pair names in the report.
    collisions={}
    cached={}
    pairs=[(a,b) for a,b in combinations(surfaces,2)
           if surfaces[a][2]!=surfaces[b][2] and (a not in original or b not in original or 'Screen_Linen' in (a,b))]
    cases = [(g,i) for g in [*actions, 'all'] for i in range(41)]
    for active,step in cases:
        t=step/40
        for label,group in actions.items():
            t = step/40 if active in (label,'all') else 0
            for name,prop,axis,lo,hi in group:
                o=objects[name]
                if prop=='rotation_euler':
                    o.rotation_mode='XYZ'
                getattr(o,prop)[axis]=lo+(hi-lo)*t
        bpy.context.view_layer.update()
        for name,(verts,faces,group) in surfaces.items():
            if not group and name in cached:
                continue
            world=objects[name].matrix_world
            pts=[world@v for v in verts]
            arr=np.array(pts)
            cached[name]=(arr.min(axis=0),arr.max(axis=0),BVHTree.FromPolygons(pts,faces))
        for a,b in pairs:
            alo,ahi,at=cached[a]
            blo,bhi,bt=cached[b]
            if np.all(ahi>=blo) and np.all(bhi>=alo) and at.overlap(bt):
                collisions.setdefault(a+' | '+b,[]).append([active,step])
    return collisions, len(pairs), len(cases)

def cloth_events(rows):
    return {(tuple(sorted(key.split(' | '))),active,sample)
            for key,hits in rows.items() if 'Screen_Linen' in key.split(' | ')
            for active,sample in hits}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT/'site/src/scene/assets/room-c2.glb'))
original_contacts,_,_=sweep()
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'tools/blender/cache/room/room-master.blend'))
observed,count,steps=sweep()
new_parts={k:v for k,v in observed.items() if not set(k.split(' | '))<=original}
baseline_cloth=cloth_events(original_contacts)
current_cloth=cloth_events(observed)
extra=sorted(current_cloth-baseline_cloth)
out=ROOT/'交付/V17_视觉验收/GateC/14.1-clearance.json'
out.write_text(json.dumps(dict(samples=steps,pairs=count,newAgainstDifferentMotionGroups=new_parts,
    sourceClothContactSamples=len(baseline_cloth),candidateClothContactSamples=len(current_cloth),
    addedClothContactSamples=extra,
    method='World-space triangle BVH; 41 steps x six independent motions and one simultaneous sweep. Old cloth contacts compared to source. Fixed/fixed, same rigid parent and other unmodified original pairs excluded.'),indent=2)+'\n','utf8')
print(out, 'added part contacts:',len(new_parts), 'added cloth contacts:',len(extra))
assert not new_parts and not extra
