"""Project visible surfaces into each fixed film gate and ray-test sun occlusion."""
import json
import math
import struct
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_v17_desk_assets import CACHE, OUT, setup_camera

def build_tree(objects):
    vertices=[]; faces=[]; names=[]
    deps=bpy.context.evaluated_depsgraph_get()
    for obj in objects:
        evaluated=obj.evaluated_get(deps)
        data=evaluated.to_mesh()
        try:
            offset=len(vertices)
            vertices.extend(evaluated.matrix_world@v.co for v in data.vertices)
            faces.extend(tuple(offset+i for i in poly.vertices) for poly in data.polygons)
            names.extend([obj]*len(data.polygons))
        finally:
            evaluated.to_mesh_clear()
    return BVHTree.FromPolygons(vertices,faces),names

def main():
    bpy.ops.wm.open_mainfile(filepath=str(CACHE/'desk-gallery.blend'))
    scene=bpy.context.scene
    objects=[o for o in scene.objects if o.type in ('MESH','CURVE') and not o.hide_render]
    visible,names=build_tree([o for o in objects if o.visible_camera])
    leaf,_=build_tree([o for o in objects if o.get('mask')=='leaf'])
    cutters,_=build_tree([o for o in objects if o.get('offlineOnly')])
    views=json.loads((OUT/'layers-v17.json').read_text(encoding='utf8'))['views']
    moving_book=set(bpy.data.objects['Book_Pivot'].children_recursive)
    profiles=json.loads(Path(__file__).with_name('gallery-lights.json').read_text())
    folder=CACHE/'gallery-masks'
    folder.mkdir(exist_ok=True)
    for fit,(w,h) in [('wide',(384,207)),('narrow',(256,226))]:
        cam=setup_camera(views,fit)
        fr=cam.data.view_frame(scene=scene)
        x0,x1=min(v.x for v in fr),max(v.x for v in fr)
        y0,y1=min(v.y for v in fr),max(v.y for v in fr)
        rays=[]
        for row in range(h):
            for col in range(w):
                ray=cam.matrix_world.to_3x3()@Vector((x0+(col+.5)/w*(x1-x0),y1-(row+.5)/h*(y1-y0),fr[0].z))
                point,normal,index,dist=visible.ray_cast(cam.location,ray.normalized(),8)
                rays.append((point,normal,names[index] if index is not None else None,dist))
        def save(name,values):
            # Binary PGM, scalar intensity (no display transform).
            (folder/f'{name}-{fit}.pgm').write_bytes(f'P5\n{w} {h}\n255\n'.encode()+bytes(values))
        save('depth',[max(0,min(255,round((1.6-d)*255/1.5))) if d else 0 for _,_,_,d in rays])
        for channel in ['curtain','cup']:
            save(channel+'_mask',[255 if obj and obj.get('mask')==channel else 0 for _,_,obj,_ in rays])
        for key,data in profiles.items():
            az,alt=map(math.radians,data['sun'][:2])
            direction=Vector((-math.cos(az)*math.cos(alt),math.sin(az)*math.cos(alt),math.sin(alt)))
            sun=[]; shadow=[]
            for point,normal,obj,_ in rays:
                sunval=shad=0
                if point is not None and data['sun'][3]>0 and obj not in moving_book:
                    orig=point+normal*.0003
                    shad=255 if leaf.ray_cast(orig,direction,.9)[0] is not None and normal.dot(direction)>0 else 0
                    ax=(point.x+.25)/.48; ay=(point.y+.03)/.53
                    footprint=max(0,1-ax*ax-ay*ay)
                    if cutters.ray_cast(orig,direction,.92)[0] is None:
                        sunval=round(255*footprint*max(0,normal.dot(direction)))
                sun.append(sunval);shadow.append(shad)
            save('sunbeam_mask-'+key,sun);save('leaf_shadow_mask-'+key,shadow)
if __name__=='__main__':main()
