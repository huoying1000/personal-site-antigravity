"""Run with Blender -b --python-exit-code 1 -P tools/blender/build_v17_desk_assets.py."""
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from math import sin, cos, pi, radians

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from v17_pbr_materials import surface, textile, wood
ROOT = HERE.parents[1]
PUB = ROOT / "site/public"
OUT = PUB / "v17"
CACHE = HERE / "cache"
QA = ROOT / "交付/V17_视觉验收"
for directory in (OUT, CACHE, QA):
    directory.mkdir(exist_ok=True, parents=True)

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")

def gl(pos):
    return Vector((pos[0], -pos[2], pos[1]))

def mesh(name, verts, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o

def cube(name, pos, size, mat, bevel=.001):
    x,y,z = [v/2 for v in size]
    v = [(a*x,b*y,c*z) for c in (-1,1) for b in (-1,1) for a in (-1,1)]
    f = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
    o = mesh(name,v,f,mat)
    o.location = pos
    if bevel:
        m = o.modifiers.new("Hand eased arris", 'BEVEL')
        m.width, m.segments = bevel, 3
        o.modifiers.new("Face normals",'WEIGHTED_NORMAL')
    return o

def turned(name, pos, profile, mat, sides=64, pleat=0):
    """Closed body of revolution. Profile lists (radius, height) from bottom to top."""
    verts, faces = [], []
    for r,z in profile:
        for i in range(sides):
            a = 2*pi*i/sides
            radius = r*(1+pleat*cos(36*a))
            verts.append((radius*cos(a),radius*sin(a),z))
    for j in range(len(profile)-1):
        for i in range(sides):
            a,b = j*sides+i, j*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
    o = mesh(name,verts,faces,mat)
    o.location = pos
    for poly in o.data.polygons[:-2]:
        poly.use_smooth=True
    return o

def stroke(name, points, radius, mat):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.resolution_u=9
    c.bevel_resolution=3
    c.bevel_depth=radius
    s=c.splines.new('BEZIER')
    s.bezier_points.add(len(points)-1)
    for knot, pos in zip(s.bezier_points,points):
        knot.co=pos
        knot.handle_left_type=knot.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c)
    bpy.context.collection.objects.link(o)
    c.materials.append(mat)
    return o

def aim(o, target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def setup_camera(views, fit):
    scene=bpy.context.scene
    v=views[fit]
    cam=scene.camera
    if not cam:
        data=bpy.data.cameras.new("Film gate")
        cam=bpy.data.objects.new("Film gate",data)
        scene.collection.objects.link(cam)
        scene.camera=cam
    cam.location=gl(v['camera']['position'])
    aim(cam,gl(v['camera']['target']))
    w,h=v['canvas']
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.lens=cam.data.sensor_width/(2*math.tan(radians(v['fov'])/2)*w/h)
    cam.data.clip_start=.005
    scene.render.resolution_x,scene.render.resolution_y=w,h
    bpy.context.view_layer.update()
    for anchor in v['anchors'].values():
        ndc=world_to_camera_view(scene,cam,gl(anchor['world']))
        anchor['pixel']=[ndc.x*w,(1-ndc.y)*h]
    return cam

def lamp(name, kind, pos, target, power, color, size):
    data=bpy.data.lights.new(name,kind)
    data.energy=power
    data.color=color
    if kind=='AREA':
        data.shape='DISK'
        data.size=size
    elif kind=='SPOT':
        data.shadow_soft_size=.009
        data.spot_size=radians(size)
        data.spot_blend=.72
    o=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(o)
    o.location=pos
    aim(o,target)
    return o

def lighting(night):
    for o in list(bpy.context.scene.objects):
        if o.type=='LIGHT':
            bpy.data.objects.remove(o,do_unlink=True)
    scene=bpy.context.scene
    scene.world.color=(.017, .022, .031) if night else (.15,.17,.2)
    lamp("Key | linen pool" if night else "Key | west casement",'SPOT' if night else 'AREA',
         (-.39,.088,.187) if night else (-.62,.10,.61),(-.21,-.13,.01),
         19 if night else 48,(1,.53,.21) if night else (1,.78,.55),96 if night else .24)
    lamp("Soft reflected daylight","AREA",(.35,.24,.49),(-.14,.03,.03),
         2 if night else 13,(.51,.65,1) if night else (.68,.81,1),.4)

def cycles():
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        devices=[d for d in prefs.devices if d.type=='OPTIX']
        for d in prefs.devices:
            d.use=d in devices
        if devices:
            scene.cycles.device='GPU'
    except TypeError:
        pass
    scene.cycles.samples=48
    scene.cycles.use_denoising=True
    scene.cycles.seed=19
    scene.cycles.max_bounces=6
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.film_transparent=False
    bpy.context.preferences.filepaths.save_version=0

def render(path, width, height):
    s=bpy.context.scene
    s.render.resolution_x,s.render.resolution_y=width,height
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)

def export(config):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type in ('EMPTY','MESH','CURVE') and not o.get("offlineOnly"):
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/'desk-v17.glb'),use_selection=True,
        export_format='GLB',export_apply=True,export_animations=False,export_yup=True,
        export_extras=False, export_cameras=False,export_lights=False)
    write(OUT/'layers-v17.json',config)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.world=bpy.data.worlds.new("Study | environment")
    bpy.context.scene.unit_settings.system='METRIC'
    cfg=json.loads((PUB/'v14/layers.json').read_text(encoding='utf8'))
    bpy.ops.import_scene.gltf(filepath=str(PUB/'v14/desk.glb'))
    objs=bpy.data.objects
    replace=['Work surface','Lamp base','Lamp base inset','Lamp stem','Paper lamp shade','Lamp cap']
    for name in replace:
        bpy.data.objects.remove(objs[name],do_unlink=True)
    start=set(bpy.context.scene.objects)
    walnut=wood()
    brass,bs=surface("Brushed antique brass","ba9258",.26,.94)
    bs.inputs["Anisotropic"].default_value=.55
    bronze=surface("Oxidised bronze","594331",.38,.8)[0]
    paper=surface("Fawn laid paper","aa8860",.78)[0]
    ivory=surface("Ivory label","dad1a7",.81)[0]
    wax=surface("Vermilion sealing wax","922f24",.32)[0]
    ebony=surface("Ebonised pearwood","292524",.29)[0]
    linen=textile("Oatmeal pleated linen","b89565",True)
    wall=surface("Smoked sage limewash","5d665b",.9)[0]
    cork=surface("Mounted cocoa cork","725037",.84)[0]
    enamel=surface("Painted sash | forest green","384a40",.53)[0]
    sky=surface("Frosted window glass","afc0b9",.71)[0]
    for o in list(bpy.context.scene.objects):
        if o.type!='MESH' or o.name not in cfg['staticDepthNodes']:
            continue
        name=o.name
        m=None
        if name=='Back wall': m=wall
        elif name=='Cork insert': m=cork
        elif name=='Window light': m=sky
        elif name.startswith('Window'): m=enamel
        elif name.startswith(('Pin head','Rack matte metal')): m=brass
        elif name.startswith(('Paper tab','Paper stack','Index tab')): m=ivory
        elif name.startswith(('Mitered','Support foot','Board stand','Rack wooden','Back rail','Apron','Oak inset','Leg')): m=walnut
        elif name=='Folder': m=paper
        if m:
            for slot in o.material_slots: slot.material=m
    for height,depth in ((.062,.008),(.073,.004)):
        cube("Dado | moulding",(0,.387,height),(2.4,depth,.004),enamel,.001)
    # Five long planks. Move geometry origin between planks for distinct grain phases.
    pitch=.76/5
    for i in range(5):
        o=cube("Work surface" if i==2 else f"Walnut stave {i+1}",
               (0,-.38+pitch*(i+.5),-.023),(1.165,pitch-.0008,.046),walnut,.0018)
        dx=.073*i
        for v in o.data.vertices:
            v.co.x+=dx
        o.location.x-=dx
    cube("Rounded front lipping",(0,-.383,-.025),(1.168,.009,.04),walnut,.0035)
    lx,ly=-.435,.14
    turned("Lamp base",(lx,ly,0),[(.049,0),(.052,.003),(.05,.011),(.042,.014)],walnut,96)
    turned("Lamp base inset",(lx,ly,.014),[(.031,0),(.032,.001),(.028,.004),(.013,.006)],brass)
    stem=stroke("Lamp stem",[(lx,ly,.018),(lx,ly,.143),(lx+.003,ly,.22),
        (lx+.031,ly-.011,.244),(lx+.052,ly-.032,.228)],.0038,brass)
    shade_pos=(lx+.052,ly-.032,.175)
    # Hollow pleated wall, lower edge and inner return. Both ends leave a light aperture.
    def shade():
        sides=216
        rings=[(.061,0),(.062,.002),(.033,.053),(.031,.055),(.029,.054),(.059,.001)]
        verts=[]; faces=[]
        for r,z in rings:
            for i in range(sides):
                a=2*pi*i/sides
                rr=r*(1+.036*cos(36*a))
                verts.append((rr*cos(a),rr*sin(a),z))
        for j in range(len(rings)):
            for i in range(sides):
                k=(j+1)%len(rings)
                faces.append((j*sides+i,j*sides+(i+1)%sides,k*sides+(i+1)%sides,k*sides+i))
        o=mesh("Paper lamp shade",verts,faces,linen)
        o.location=shade_pos
    shade()
    turned("Lamp cap",(*shade_pos[:2],.23),[(.013,0),(.013,.002),(.005,.006)],brass)
    root=bpy.data.objects.new("DeskLamp_V17",None)
    bpy.context.collection.objects.link(root)
    for n in ('Lamp stem','Lamp base','Lamp base inset','Paper lamp shade','Lamp cap'):
        objs[n].parent=root
    # Shallow stationery tray with open interior, bottom and walls.
    tx,ty=.075,.144
    cube("Stationery tray | bed",(tx,ty,.003),(.204,.094,.006),walnut,.003)
    for sign in (-1,1):
        cube("Tray | long lip",(tx,ty+sign*.046,.009),(.205,.005,.015),walnut,.002)
        cube("Tray | end grain",(tx+sign*.1,ty,.009),(.005,.088,.015),walnut,.002)
    turned("Brass paperweight",(tx+.047,ty+.007,.006),[(.023,0),(.025,.002),(.025,.017),(.024,.019),(.021,.02)],brass,112)
    for j in range(3):
        turned("Weight | engraved lathe ring",(tx+.047,ty+.007,.012+.0015*j),[(.0251,0),(.0252,.0003)],bronze)
    pen=turned("Pen | ebony barrel",(tx-.075,ty-.029,.010),[(.0033,0),(.0041,.007),(.004,.093),(.0031,.109)],ebony)
    pen.rotation_euler.y=pi/2
    nib=turned("Pen | brass nib",(tx+.033,ty-.029,.010),[(.0034,0),(.0034,.004),(.0002,.019)],brass,24)
    nib.rotation_euler.y=pi/2
    glass,bs=surface("Midnight ink glass","15312d",.19,.22)
    bs.inputs["Coat Weight"].default_value=.48
    turned("Inkwell | fluted bottle",(tx-.060,ty+.013,.006),[(.014,0),(.017,.003),(.017,.025),(.011,.031),(.009,.033),(.009,.040)],glass,12)
    turned("Inkwell | screw stopper",(tx-.060,ty+.013,.046),[(.011,0),(.011,.006),(.009,.008)],brass,48)
    ex,ey=-.403,.039
    env=bpy.data.objects.new("Letter | grouped",None)
    bpy.context.collection.objects.link(env)
    env.location=(ex,ey,0);env.rotation_euler.z=radians(11)
    for i in range(3):
        o=cube("Letter | folded edge",(i*.0013,0,.0007+i*.0013),(.109,.057,.0013),paper,.0004)
        o.parent=env
    flap=mesh("Letter | envelope flap",[(-.054,.027,.0041),(.054,.027,.0041),(.002,-.010,.0044)],[(0,1,2)],paper)
    flap.parent=env
    seal=turned("Seal | thumbed vermilion",(0,-.002,.0044),[(.0098,0),(.012,.001),(.011,.0038),(.009,.0043)],wax,64)
    seal.parent=env
    for i in range(6):
        a=i*pi/3
        o=stroke("Seal | embossed rosette",[(0,-.002,.0085),(.002*cos(a+.6),-.002+.002*sin(a+.6),.009),(.006*cos(a),-.002+.006*sin(a),.0087)],.00043,wax)
        o.parent=env
    tag=cube("Petal bookmark",(-.031,.002,.0045),(.016,.044,.0008),ivory,.0003)
    tag.parent=env
    for i in range(5):
        t=i/4
        x,y=-.032+.003*t,-.014+.027*t
        leaf=mesh("Pressed meadow leaf",[(x,y,.0051),(x+.004,y+.002,.0052),(x+.006,y+.006,.0051),(x+.002,y+.005,.0051)],[(0,1,2,3)],bronze)
        leaf.parent=env
    # All these objects participate in depth when the fixed photograph is projected.
    added=[o.name for o in bpy.context.scene.objects if o not in start and o.type in ('CURVE','MESH')]
    cfg['staticDepthNodes']=list(dict.fromkeys(cfg['staticDepthNodes']+added))
    cfg['source']={'baseline':'v14/desk.glb','environment':'Authored locally for V17; original public board, rack and print retained'}
    # A little more leftward room and lower eyeline. Keep narrow framing independent.
    for fit, eye, target in [('wide',(-.109,.232,.595),(-.171,.038,-.012)),('narrow',(-.143,.28,.596),(-.205,.034,.027))]:
        v=cfg['views'][fit]
        v['camera']['position']=eye
        v['camera']['target']=target
        forward=(Vector(target)-Vector(eye)).normalized()
        right=forward.cross(Vector((0,1,0))).normalized()
        v['camera']['up']=list(right.cross(forward).normalized())
        setup_camera(cfg['views'],fit)
    cycles()
    setup_camera(cfg['views'],'wide')
    lighting(False)
    export(cfg)
    bpy.ops.wm.save_as_mainfile(filepath=str(CACHE/'desk-room-env.blend'))
    for key in ('day','night'):
        lighting(key=='night')
        render(QA/f'11_2_blender_desk_{key}.png',1440,775)

if __name__=='__main__':
    build()
