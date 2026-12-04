"""Validate paper relief at the six contract poses, including Blender-evaluated accordion feet."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_v17_hero_book import pose
from build_v17_desk_assets import OUT,QA,write

def surface_tree(o):
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=ev.to_mesh()
    try:
        return BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
    finally:
        ev.to_mesh_clear()

cfg=json.loads((OUT/'layers-v17.json').read_text(encoding='utf8'))
hinge=bpy.data.objects['P110_Card_Hinge']
pivot=hinge.matrix_world.translation.copy()
spec=cfg['popup']['layers']
pages=[bpy.data.objects[f'{side} deckle gathering 24'] for side in ('Right','Left')]
rest=[surface_tree(o) for o in pages]
rows=[]
for angle in cfg['popup']['sampleAnglesDeg']:
    pose(hinge,spec,angle)
    bodies=[bpy.data.objects[item['node']] for item in spec]
    fixed=[(o.name,surface_tree(o)) for o in bodies]
    hits=[]
    for i,(name,t) in enumerate(fixed):
        hits.extend([name+' x '+p.name for p,f in zip(pages,rest) if t.overlap(f)])
        hits.extend([name+' x '+n for n,f in fixed[i+1:] if t.overlap(f)])
    card=surface_tree(bpy.data.objects['Illustrated card geometry'])
    hits.extend(['main card x '+p.name for p,f in zip(pages,rest) if card.overlap(f)])
    rows.append(dict(angle=angle,collisions=hits,hingeDriftMetres=(hinge.matrix_world.translation-pivot).length,
        reliefMaxZMetres=max((o.matrix_world@Vector(v)).z for o in bodies for v in o.bound_box)))
report=dict(rows=rows,gatheringsPerSide=24,sourceGLB='v14/desk.glb',remaining='Runtime ray, morph and spring playback deferred to Phase 12.')
write(QA/'11.3_纸雕净空.json',report)
print(rows)
assert all(not r['collisions'] and r['hingeDriftMetres']<1e-7 for r in rows)
