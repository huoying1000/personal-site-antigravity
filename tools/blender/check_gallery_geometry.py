"""Check the sweep against fixed still life and project visibility in both film gates."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gallery_masks import build_tree
from build_v17_desk_assets import CACHE, OUT, QA, setup_camera, write

def main():
    bpy.ops.wm.open_mainfile(filepath=str(CACHE/'desk-gallery.blend'))
    hero=bpy.data.objects['Book_Pivot']
    hinge=bpy.data.objects['P110_Card_Hinge']
    group=bpy.data.collections['Gate A2 | fixed gallery, bake only']
    gallery=[o for o in group.objects if o.type in ('MESH','CURVE')]
    tree,_=build_tree(gallery)
    rest=hinge.rotation_euler.copy()
    views=json.loads((OUT/'layers-v17.json').read_text(encoding='utf8'))['views']
    out=[]
    for deg in [0,12,25.8,34,43]:
        hinge.rotation_euler.x=rest.x+math.radians(deg)
        bpy.context.view_layer.update()
        book,objects=build_tree([o for o in hero.children_recursive if o.type in ('MESH','CURVE')])
        collisions=len(tree.overlap(book))
        for fit in views:
            cam=setup_camera(views,fit)
            blocked=checked=0
            for o in set(objects):
                for i in (0,2,5,7):
                    v=o.matrix_world@Vector(o.bound_box[i])-cam.location
                    if tree.ray_cast(cam.location,v.normalized(),v.length)[0] is not None: blocked+=1
                    checked+=1
            out.append(dict(degrees=deg,view=fit,intersections=collisions,projectionProbes=checked,blocked=blocked))
            assert collisions==0 and blocked==0,(deg,fit,collisions,blocked)
    support={}
    for name in ['Vase | hollow ash stoneware','Cup | walnut coaster','Cup | wheel thrown','Architect scale | brass']:
        o=bpy.data.objects[name]
        support[name]=min((o.matrix_world@Vector(p)).z for p in o.bound_box)
    write(QA/'12.5/geometry.json',dict(sweep=out,supportZMetres=support,blender=bpy.app.version_string,
        geometryCount=len(gallery),leafCount=sum(o.get('mask')=='leaf' for o in gallery)))
if __name__=='__main__':main()
