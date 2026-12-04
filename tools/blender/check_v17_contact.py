"""Use Blender evaluated triangles to test hero sweep against new desk props."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from build_v17_desk_assets import QA,write

def tree(obj,deps):
    evaluated=obj.evaluated_get(deps)
    data=evaluated.to_mesh()
    try:
        return BVHTree.FromPolygons([evaluated.matrix_world@v.co for v in data.vertices],
                                    [list(p.vertices) for p in data.polygons])
    finally:
        evaluated.to_mesh_clear()

def check():
    stage=sys.argv[sys.argv.index('--')+1]
    high=bpy.data.objects['P110_Card_Hinge']
    deps=bpy.context.evaluated_depsgraph_get()
    fixed=[o for o in bpy.context.scene.objects if o.name.startswith(('Pen |','Letter |','Brass paperweight','Seal |','Pressed meadow','Stationery tray','Tray |','Lamp ','DeskLamp','Inkwell','Petal bookmark','Paper lamp')) and o.type in ('MESH','CURVE')]
    solids={o.name:tree(o,deps) for o in fixed}
    angles={}
    for angle in (0,12,25.8,32,43,65):
        high.rotation_mode='XYZ'
        high.rotation_euler.x=math.radians(angle)
        bpy.context.view_layer.update()
        conflicts=[]
        for o in high.children_recursive:
            if o.type not in ('MESH','CURVE'):continue
            moving=tree(o,deps)
            for name,other in solids.items():
                if moving.overlap(other):
                    conflicts.append([o.name,name])
        angles[str(angle)]=conflicts
    write(QA/(stage+'_折轴净空.json'),dict(fixedProps=list(solids),collisionPairsByDegrees=angles,
          method='Blender evaluated mesh BVH overlap in world metres. Tests moving card vs surrounding props.'))
    if any(angles.values()):
        raise ValueError(angles)
check()
