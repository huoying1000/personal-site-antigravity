"""Phase 14.1. Author geometry in the original GLB's local XYZ (metres, Y up).
Run Blender -b --python-exit-code 1 -P tools/blender/upgrade_v17_room.py.
The modelling file retains individual parts; export batches additions by rigid parent.
"""
from pathlib import Path
from math import sin, cos, pi, radians
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_v17_desk_assets import (CACHE, OUT, QA, ROOT, aim, cube, cycles, gl, lamp,
                                    mesh, render, stroke, surface, turned)
from v17_pbr_materials import color

SOURCE = ROOT / 'site/src/scene/assets/room-c2.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
objects = bpy.data.objects
room = objects['C1_Room']
cache = CACHE / 'room'
cache.mkdir(exist_ok=True)
parts = []
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'


def solid(name, hue, rough=.76, metal=0):
    return surface(name, hue, rough, metal)[0]


def printed_surface(name, hue, kind):
    """Small seamless authored colour plates; standard sRGB images survive GLB export."""
    mat = solid(name, hue)
    h, w = 128, 512 if kind == 'wood' else 192
    y, x = np.mgrid[:h, :w]
    u, v = 2*pi*x/w, 2*pi*y/h
    rng = np.random.default_rng(104)
    grain = rng.normal(0, 1, (h, w))
    if kind == 'wood':
        rings = 17*v + .95*np.sin(u) + .42*np.sin(2*u + 4*v)
        variation = 5*np.sin(rings) + 3*np.cos(3*rings) + 1.7*grain
    elif kind == 'stone':
        variation = 3*np.sin(u + 2*v) + 2*np.sin(4*u - v) + 2.8*grain
        variation -= 12*(grain > 1.8)
    else:
        variation = 2*np.sin(39*u) + 3*np.cos(42*v) + grain
    image = bpy.data.images.new(name, width=w, height=h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    for i in range(3):
        rgba[:,:,i] = np.clip((int(hue[i*2:i*2+2],16) + variation)/255, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = str(cache / (kind + '.png'))
    image.file_format = 'PNG'
    image.save()
    image.pack()
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat


walnut = printed_surface('Quarter sawn walnut', '76513b', 'wood')
stone = printed_surface('Honed shell limestone', 'd5c6ab', 'stone')
linen = printed_surface('Flax linen', 'd6c9a7', 'linen')
sage = solid('Eucalyptus paper', '637970')
pine = solid('Bookcloth bottle green', '304f47')
ochre = solid('Ochre board', 'bf904d')
clay = solid('Burnt sienna', 'ad6047')
ivory = solid('Uncoated cotton', 'efe3c9')
ink = solid('Carbon paper', '353632')
brass = solid('Satin aged brass', 'bb955c', .35, .72)
mist = solid('Glazing', 'c9e1da', .21)
bs = mist.node_tree.nodes.get('Principled BSDF')
bs.inputs['Alpha'].default_value = .075
mist.surface_render_method = 'DITHERED'


def attach(o, parent):
    o.parent = objects[parent] if isinstance(parent, str) else parent
    parts.append(o)
    return o


def box(name, p, size, mat, parent=room, bevel=.0009, angle=0):
    o = cube(name, gl(p), (size[0],size[2],size[1]), mat, bevel)
    o.rotation_euler.z = radians(angle)
    for mod in o.modifiers:
        if mod.type == 'BEVEL':
            mod.segments = 1
    return attach(o, parent)


def lathe(name, p, profile, mat, parent=room, sides=32, pleat=0):
    return attach(turned(name, gl(p), profile, mat, sides, pleat), parent)


def line(name, points, thick, mat, parent=room):
    o = stroke(name, [gl(p) for p in points], thick, mat)
    o.data.resolution_u = 3
    o.data.bevel_resolution = 1
    return attach(o, parent)


def card(name, xy, depth, thickness, mat, parent=room):
    """Silhouette cut through the full sheet, facing the visitor (+Z)."""
    n = len(xy)
    verts = [gl((x,y,z)) for z in (depth, depth+thickness) for x,y in xy]
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return attach(mesh(name, verts, faces, mat), parent)


def disc(name, x,y,z,r,mat,parent):
    return card(name, [(x+r*cos(i*pi/20),y+r*sin(i*pi/20)) for i in range(40)],z,.0012,mat,parent)


def assign(o, mat):
    o.data = o.data.copy() if o.data.users > 1 else o.data
    o.data.materials.clear()
    o.data.materials.append(mat)


def planar_uv(o):
    if o.type != 'MESH':
        return
    uv = o.data.uv_layers.active or o.data.uv_layers.new(name='Cut face UV')
    for face in o.data.polygons:
        axis = max(range(3),key=lambda a: abs(face.normal[a]))
        u,v = ((1,2),(0,2),(0,1))[axis]
        for i in face.loop_indices:
            point = o.data.vertices[o.data.loops[i].vertex_index].co + o.location
            uv.data[i].uv = (point[u]*2.4, point[v]*4.6)


# Original names, origin and parent transforms stay intact. Dress surfaces in place.
for o in list(scene.objects):
    if o.type != 'MESH':
        continue
    n = o.name
    if n.startswith(('Floor_', 'Bench_Side','Drawer_Side','Chest_Side','Back_Oak','Oak_Plinth','Rear_Cap','Interest_Ledge','Reading_Plinth','Chest_Top')):
        assign(o, walnut)
        planar_uv(o)
    elif n in ('Back_Plaster','Workbench_Top'):
        assign(o, stone)
        planar_uv(o)
    elif n in ('Back_Lower_Panel','Drawer_Base','Shadow_Sweep','Make_Hit','Unfinished_Hit','Left_Inset','Right_Inset'):
        assign(o, pine if n != 'Shadow_Sweep' else solid('Studio sweep','726757'))
    elif n in ('Screen_Linen','Thought_Hit','Together_Hit','Board_Right_Leaf'):
        assign(o, linen if n=='Screen_Linen' else pine)
        planar_uv(o)

# A stepped 48 mm base sits entirely above the original shadow catcher.
# The old foundation becomes the lower reveal; chamfers are 45 degrees.
box('Exhibition plinth', (0,-.039,0), (1.304,.048,.87), walnut, bevel=.008)
box('Foot reveal', (0,-.064,0), (1.278,.012,.846), ink, bevel=.003)
box('Brass stringing', (0,-.049,.4345), (1.272,.0018,.002), brass)
box('Inset plate bed', (-.39,-.032,.435), (.146,.021,.0018), ink)
box('Brushed plate', (-.39,-.032,.436), (.138,.016,.0018), brass)
for x in (-.451,-.329):
    disc('Plate rivet',x,-.032,.437,.0017,ink,room)

# New open side bay extends forward of the solid historical wall, letting light through.
for z in (-.103,.192):
    box('Window pier',(-.602,.318,z),(.028,.636,.024),stone)
for y in (.172,.548):
    box('Window reveal',(-.602,y,.045),(.030,.023,.286),walnut)
for z in (-.004,.094):
    box('Window mullion',(-.602,.360,z),(.014,.354,.009),walnut)
for y in (.301,.421):
    box('Window transom',(-.602,y,.045),(.014,.008,.274),walnut)
box('Thin low reflection glazing',(-.612,.36,.046),(.001,.35,.27),mist,bevel=0)
box('Folded paper wall',(-.602,.079,.045),(.014,.158,.286),sage)
box('Sill',(-.594,.161,.045),(.058,.013,.313),ivory)
box('Skirting',(-.583,.027,.043),(.014,.031,.295),walnut)

# Raised, die-cut pediment with a stepped crest and low-relief printer's sun.
crown=[(-.616,.56),(.616,.56),(.616,.626),(.455,.626),(.455,.652),(.294,.652),
       (.294,.671),(.16,.671),(.16,.691),(-.16,.691),(-.16,.671),(-.294,.671),
       (-.294,.652),(-.455,.652),(-.455,.626),(-.616,.626)]
card('Gallery crown back', crown,-.398,.014,walnut)
card('Pressed paper cornice',[(x*.987,.56+(y-.56)*.91) for x,y in crown],-.384,.004,stone)
box('Crown brass rule',(0,.613,-.377),(1.16,.002,.003),brass)
disc('Atelier seal',0,.638,-.378,.020,ochre,room)
for x in (-.55,-.505,-.075,-.03,.015,.06,.50,.545):
    box('Wainscot stile',(x,.079,-.337),(.007,.12,.005),walnut)
box('Skirting at rear',(0,.028,-.337),(1.166,.026,.01),walnut)

# A shallow pleat in the linen carries the printed pigment through the hem.
# The ink shares the actual cloth surface, so it cannot clip through the roller.
sw, sh = 384, 384
vv, uu = np.mgrid[0:1:complex(sh), 0:1:complex(sw)]
rgb = np.empty((sh, sw, 4), dtype=np.float32)
rgb[:] = (0.83, 0.79, 0.68, 1)
def pigment(mask, value):
    rgb[mask,:3] = [int(value[i:i+2],16)/255 for i in (0,2,4)]
inside=(uu>.08)&(uu<.92)&(vv>.11)&(vv<.88)
pigment(inside & (((uu-.64)*1.04)**2+(vv-.68)**2 < .114**2),'c89956')
for skyline,hue in (([.33,.43,.51,.42,.52,.61,.70],'859790'),
                    ([.38,.44,.33,.40,.35,.48,.40],'ad674e'),
                    ([.19,.27,.235,.30,.22,.25,.20],'3a554d')):
    pigment(inside & (vv<np.interp(uu,np.linspace(.08,.92,len(skyline)),skyline)),hue)
rgb[:,:,:3] += (.006*np.sin(uu*90*pi)+.003*np.sin(vv*150*pi))[:,:,None]
image=bpy.data.images.new('Relief print on woven linen',width=sw,height=sh,alpha=False)
image.pixels.foreach_set(rgb.ravel())
image.filepath_raw=str(cache/'linen-print.png')
image.file_format='PNG'
image.save()
image.pack()
print_mat=solid('Atelier landscape on flax','d6c9a7')
tex=print_mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=image
print_mat.node_tree.links.new(tex.outputs['Color'],print_mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
cloth=objects['Screen_Linen']
verts=[]
faces=[]
for row in range(9):
    for col in range(49):
        u,v=col/48,row/8
        relief=.0016*sin(u*16*pi)*sin(pi*v)
        verts.append(gl(((u-.5)*.314,(v-.5)*.302,relief)))
for row in range(8):
    for col in range(48):
        i=row*49+col
        faces.append((i,i+1,i+50,i+49))
data=bpy.data.meshes.new('Woven pleat surface')
data.from_pydata(verts,[],faces)
data.update()
cloth.data=data
data.materials.append(print_mat)
uv=data.uv_layers.new(name='Flat print')
for loop in data.loops:
    row,col=divmod(loop.vertex_index,49)
    uv.data[loop.index].uv=(col/48,row/8)
cloth.modifiers.new('Rolled fabric backing','SOLIDIFY').thickness=.0012

# A framed relief print stays on the wall when the working projection cloth is rolled up.
box('Letterpress frame',(-.305,.348,-.341),(.330,.267,.012),walnut)
box('Cotton mount',(-.305,.348,-.334),(.313,.251,.002),ivory)
for j,mat in enumerate((ochre,clay,pine)):
    cx,base=-.305+j*.015,.247
    radius=.104-j*.025
    outline=[(cx-radius,base),(cx+radius,base)]
    outline.extend((cx+radius*cos(t*pi/36),.36+radius*sin(t*pi/36)) for t in range(37))
    card('Die cut arch',outline,-.332+j*.002,.0013,mat)
disc('Print colophon',-.22,.425,-.329,.018,clay,room)
assign(objects['Axle'],walnut)
planar_uv(objects['Axle'])

# The work drawer carries a tool and a concertina maquette alongside the original sketch stack.
drawer='Drawer_Travel'
line('Half moon pull',[(-.048,.043,.204),(-.036,.03,.221),(0,.025,.228),(.036,.03,.221),(.048,.043,.204)],.0033,brass,drawer)
box('Boxwood rule',(.135,.011,.035),(.019,.005,.202),ochre,drawer)
for i in range(17):
    box('Engraved rule',(.131,.0137,-.049+i*.01),(.009 if i%5==0 else .005,.0005,.0008),ink,drawer,0)


def folded(name, x,y,z,w,d,h,mat,parent):
    verts=[gl((x+w*i/6,y+(h if i%2 else 0),z+edge*d)) for edge in (0,1) for i in range(7)]
    o=attach(mesh(name,verts,[(i,i+7,i+8,i+1) for i in range(6)],mat),parent)
    o.modifiers.new('Folded paper thickness','SOLIDIFY').thickness=.0008


folded('Concertina study',-.073,.009,-.082,.137,.060,.026,clay,drawer)
small='Small_Drawer_Travel'
lathe('Thread spool',(.03,.006,-.048),[(.016,0),(.016,.003),(.011,.004),(.011,.019),(.015,.02),(.015,.023)],ochre,small)
lathe('Wrapped thread',(.03,.010,-.048),[(.013,i*.0018) if i%2==0 else (.012,i*.0018) for i in range(9)],clay,small)
folded('Unfinished fold',-.048,.006,-.067,.046,.044,.016,ivory,small)
line('Small bail',[(-.017,.025,.068),(0,.019,.076),(.017,.025,.068)],.003,brass,small)

# Binding loops sit just outside the page silhouette on a continuous axle.
for x in (-.074,.074):
    box('Binding foot',(x,.113,-.036),(.006,.003,.006),brass,'Now_Calendar')
for x in (-.076,.076):
    line('Wire binding',[(x,.114+.009*cos(a*pi/8),-.035+.009*sin(a*pi/8)) for a in range(17)],.0014,brass,'Now_Calendar')
for i in range(3):
    box('Calendar foredge',(0,.014+i*.0016,-.018),(.134,.0012,.007),ivory,'Now_Calendar')
for i in range(5):
    box('Sewn signature',(.077,.008+i*.0028,.0788),(.146,.0011,.0016),ochre,'Thought_Notebook')
for i in range(8):
    box('Letterpress grid',(.031+.012*i,.0193,0),(.00065,.0002,.117),sage,'Thought_Notebook',0)
box('Cloth binding',(.006,.0035,0),(.010,.006,.165),clay,'Notebook_Spine')
for side,parent in ((1,'Board_Left_Hinge'),(-1,'Board_Right_Hinge')):
    for y in (-.08,.08):
        box('Brass-edged leaf',(side*.071,y,.005),(.135,.005,.003),walnut,parent)
    for x in (.007,.135):
        box('Inner fillet',(side*x,0,.005),(.004,.16,.003),walnut,parent)
    for k,mat in enumerate((ochre,sage,ivory)):
        x=side*(.033+k*.02)
        card('Cut-paper herbarium',[(x-.006,-.034+k*.015),(x+.016,-.015+k*.015),(x+.01,.020+k*.015)],.006,.001,mat,parent)
    disc('Paper pin',side*.052,.045,.008,.005,brass,parent)
    # The inner face is exposed by the existing outward hinge at full travel.
    card('Inside / specimen mount',[(side*.031,-.05),(side*.11,-.05),(side*.11,.035),(side*.031,.035)],-.0058,.001,ivory,parent)
    card('Inside / folded specimen',[(side*.04,-.032),(side*.094,-.012),(side*.087,.033),(side*.067,.008)],-.0070,.001,clay if side==1 else sage,parent)

# Freestanding bindery shelf beneath the window. No object enters a mechanism's swept volume.
for y in (.028,.115):
    box('Bindery shelf',(-.424,y,-.011),(.241,.014,.097),walnut)
for x in (-.535,-.313):
    box('Shelf side',(x,.068,-.011),(.012,.108,.098),pine)
for i,mat in enumerate((clay,ochre,linen,sage,ivory,pine)):
    x=-.50+i*.024
    box('Book spine',(x,.071,-.005),(.019,.071+(i%3)*.004,.070),mat)
    box('Foil band',(x,.052,.0305),(.016,.002,.001),brass)

for i,mat in enumerate((pine,clay)):
    top=.32+i*.011
    for y,h,m in ((top+.001,.002,mat),(top+.0055,.007,ivory),(top+.01,.002,mat)):
        box('Bench art folio',(.132,y,.099),(.094,h,.063),m,angle=-8+13*i)

# Sculptural foliage: center creases split the light across two planes of each cut leaf.
lathe('Footed earthenware',(-.486,.122,-.010),[(.020,0),(.026,.004),(.032,.036),(.034,.041),(.029,.043),(.026,.038)],clay)
for i in range(9):
    a=i*2.40
    x,y,z=-.486,.159,-.010
    dx,dz=.056*cos(a),.047*sin(a)
    tip=(x+dx,y+.070+(i%3)*.023,z+dz)
    neck=(x+dx*.33,y+.04,z+dz*.33)
    line('Plant stem',[(x,y,z),neck,tip],.00115,pine)
    mid=Vector(neck).lerp(Vector(tip),.54)
    width=Vector((-.014*sin(a),0,.014*cos(a)))
    verts=[gl(v) for v in (neck,mid-width,Vector(tip),mid+width,mid+Vector((0,.006,0)))]
    leaf=attach(mesh('Creased paper leaf',verts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],sage if i%3 else pine),room)
    leaf.modifiers.new('Card edge','SOLIDIFY').thickness=.001

# The practical matches the existing lighting preset's base and source in metres.
lathe('Lamp foot',(.469,.320,.087),[(.038,0),(.043,.004),(.04,.009),(.024,.014)],pine)
line('Lamp bracket',[(.469,.331,.087),(.470,.443,.087),(.504,.477,.088)],.0038,brass)
lathe('Pleated shade',(.504,.443,.088),[(.055,0),(.057,.002),(.028,.064),(.026,.066),(.024,.063),(.053,.001)],linen,sides=144,pleat=.045)
lathe('Lamp finial',(.504,.507,.088),[(.011,0),(.010,.004),(.004,.009)],brass)
# Surface-space UVs for generated textured parts.
for o in parts:
    planar_uv(o)

cycles()
scene.cycles.samples=32
scene.world=bpy.data.worlds.new('Atelier bounce')
bpy.ops.wm.save_as_mainfile(filepath=str(cache/'room-master.blend'))
# Export a compact rigid mesh per semantic anchor, retaining individual meshes in master.
groups = {}
for o in parts:
    groups.setdefault(o.parent, []).append(o)
for parent, group in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in group:
        o.select_set(True)
    bpy.context.view_layer.objects.active=group[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    o=bpy.context.object
    o.name='V17_'+parent.name+'_workshop'

bpy.ops.export_scene.gltf(filepath=str(OUT/'room-v17.glb'),export_format='GLB',export_apply=True,
                          export_animations=False,export_yup=True,export_cameras=False,export_lights=False)
assert (OUT/'room-v17.glb').stat().st_size < 2600000
# Put all six nodes at their existing WebGL open endpoint for the offline proofs.
def pose(t):
    for name,axis,val in [('Calendar_Pivot',0,-2.56),('Notebook_Spine',1,-2.98),
                          ('Board_Left_Hinge',2,-2.71),('Board_Right_Hinge',2,2.71),
                          ('Screen_Roll',0,-9)]:
        o=objects[name]
        o.rotation_mode='XYZ'
        o.rotation_euler[axis]=t*val
    cloth=.11+.89*t
    objects['Screen_Cloth'].scale.z=cloth
    objects['Screen_Hem'].location.z=-.302*cloth
    objects['Drawer_Travel'].location.y=-.229*t
    objects['Small_Drawer_Travel'].location.y=-(.024+.095*t)
    bpy.context.view_layer.update()


pose(1)
bpy.ops.object.camera_add()
cam=scene.camera=bpy.context.object
for night in (False,True):
    for o in list(scene.objects):
        if o.type=='LIGHT':
            bpy.data.objects.remove(o,do_unlink=True)
    cam.location=gl((.80,1.03,1.79) if not night else (.87,.83,1.42))
    aim(cam,gl((0,.255,0) if not night else (.12,.257,.015)))
    cam.data.lens=40 if not night else 55
    scene.world.color=(.16,.14,.12) if not night else (.038,.045,.074)
    lamp('Window','AREA',gl((-1.25,1.02,.25)),gl((0,.11,-.07)),62 if not night else 5,(1,.83,.64) if not night else (.52,.69,1),.26)
    lamp('Gallery bounce','AREA',gl((.6,1.5,1.1)),gl((0,.19,0)),37 if not night else 11,(1,.92,.80),1.25)
    if night:
        lamp('Linen practical','POINT',gl((.504,.442,.088)),gl((0,0,0)),6.3,(1,.56,.25),.05).data.shadow_soft_size=.016
    render(QA/f"14_1_room_v17_preview_{'night' if night else 'day'}.png",1440,900)
