"""Gate C-2 incremental model. Run room_gallery_textures.py first, then Blender -b -P this file."""
import bpy, sys, math, struct, json, subprocess
from pathlib import Path
from math import sin, cos, pi
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build_v17_desk_assets import gl, cube, mesh, turned, stroke, surface, cycles, ROOT, OUT

cache = HERE/'cache/room-gallery'
asset = 'site/public/v17/room-v17.glb'
source = cache/'gate-c.glb'
source.write_bytes(subprocess.check_output(['git','-C',str(ROOT),'show','b7b6bbe:'+asset]))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
obj=bpy.data.objects
base=set(scene.objects)
def mat(name,hex,rough=.74,metal=0):
    return surface(name,hex,rough,metal)[0]
walnut=mat('Waxed walnut trim','78533c',.43)
dark=mat('Indigo binding','364659')
brass=mat('Burnished inset','927146',.36,.65)
plaster=mat('Limewash | palette #dfd8cc','dfd8cc',.84)
flax=mat('Oat rug','d8cfc0')
ceramic=mat('Sand grog','b9aa91',.88)
green=mat('Oxide green','496456')
amber=mat('Ochre ink','b16f43')
linen=mat('Linen cover','e3d7bc')
coffee=mat('Tenmoku glaze','463633',.24)
kraft=mat('Rolled kraft','b28a5b')
weave=mat('Willow weft','ad8963')
wood=mat('Bookmatched parquet','967451',.46)
sky=mat('Sky beyond glass','dfdfbc')
muslin=mat('Unbleached voile','eee4d2')
muslin.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.59

def tex(mat, name, slot, linear=False):
    t=mat.node_tree
    im=bpy.data.images.load(str(cache/(name+'.png')),check_existing=True)
    if linear: im.colorspace_settings.name='Non-Color'
    im.pack()
    node=t.nodes.new('ShaderNodeTexImage'); node.image=im
    uv=t.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'
    t.links.new(uv.outputs[0],node.inputs[0])
    out=node.outputs[0]
    if slot=='Normal':
        normal=t.nodes.new('ShaderNodeNormalMap')
        t.links.new(out,normal.inputs['Color']); out=normal.outputs[0]
    t.links.new(out,t.nodes['Principled BSDF'].inputs[slot])
for m,name,slot,scalar in [(wood,'marquetry','Base Color',False),(wood,'marquetry-normal','Normal',True),
    (wood,'marquetry-rough','Roughness',True),(flax,'oat-flax','Base Color',False),
    (flax,'flax-normal','Normal',True),(plaster,'plaster-normal','Normal',True),(sky,'sky','Base Color',False)]:
    tex(m,name,slot,scalar)

def box(name,p,size,m,bev=.001):
    o=cube(name,gl(p),(size[0],size[2],size[1]),m,bev)
    for mod in o.modifiers:
        if mod.type=='BEVEL': mod.segments=1
    return o
def pot(name,p,profile,m,sides=32):
    return turned(name,gl(p),profile,m,sides)
def rod(name,points,r,m):
    o=stroke(name,[gl(p) for p in points],r,m)
    o.data.resolution_u=2; o.data.bevel_resolution=0
    return o
def panel(name,points,faces,m):
    return mesh(name,[gl(v) for v in points],faces,m)
def replace(o,m):
    o.data=o.data.copy()
    o.data.materials.clear(); o.data.materials.append(m)
for o in base:
    if o.name.startswith('Floor_'): replace(o,wood)
    if o.name in ('Back_Plaster','Left_Inset','Right_Inset'): replace(o,plaster)
# The original 48 mm bevelled body and its front brass line are kept.
for x in (-.652,.652):
    box('Brass return',(x,-.049,0),(.0012,.002,.848),brass,.0003)
box('Brass back',(0,-.049,-.435),(1.283,.002,.0012),brass,.0003)
box('Rear skirting',(0,.0395,-.332),(1.16,.055,.011),walnut)
box('Rear cornice',(0,.559,-.342),(1.16,.011,.017),linen)
for x,z,d in [(-.574,-.245,.258),(.574,-.300,.155)]:
    box('Side skirting',(x,.0395,z),(.012,.055,d),walnut)
# Foreground runner. Border and stitched ends share the pile top.
box('Woven runner',(.06,.0141,.245),(.93,.0042,.249),flax,.0014)
for z in (.13,.36):
    for j in range(2):
        box('Woven selvedge',(.06,.0164,z+j*.003),(.927,.0005,.0015),kraft,.0001)
for side in (-1,1):
    x=.06+side*.465
    for i in range(52):
        z=.126+i*.0046
        rod('Knotted fringe',[(x,.015,z),(x+side*.006,.013,z+.0005),
            (x+side*(.012+.002*cos(i)),.0128,z+.0015*sin(i))],.00065,linen)
# Asymmetric gathered curtain with a scalloped bias hem.
vs=[]; fs=[]
for j in range(13):
    t=j/12
    for i in range(49):
        u=i/48
        vs.append((-.579+.007*cos(10*pi*u+.42*t),.539-.337*t+.004*t*t*cos(10*pi*u),
                  -.093+(.102-.038*sin(pi*t))*u+.012*sin(pi*t)))
        if i and j:
            q=j*49+i; fs.append((q-50,q-49,q,q-1))
curtain=panel('Gathered linen at the jamb',vs,fs,muslin)
for f in curtain.data.polygons: f.use_smooth=True
back=panel('Exterior sky at 80 mm',[(-.682,.166,-.124),(-.682,.166,.214),(-.682,.56,.214),(-.682,.56,-.124)],[(3,2,1,0)],sky)
# New elevated shelf in the centre bay; both neighbouring hinged objects have clear swing arcs.
box('Picture rail',(-.023,.395,-.323),(.187,.009,.054),walnut)
for k,m in enumerate([linen,dark,green,kraft,amber]):
    h=.050+(k*7%17)*.0015; x=-.097+.016*k
    box('Clothbound spine',(x,.3995+h/2,-.321),(.014,h,.037),m)
    box('Spine tooling',(x,.410,-.3015),(.010,.0013,.001),brass,0)
pot('Shelf jar',(.034,.4,-.324),[(.014,0),(.02,.019),(.018,.031),(.012,.032),(.011,.037)],ceramic)
# Printed diptych between the projection screen and the folding specimen board.
box('Picture moulding',(-.024,.490,-.342),(.168,.130,.014),walnut)
box('Wove paper mount',(-.024,.490,-.333),(.159,.121,.003),linen)
panel('Ochre lithograph',[(-.09,.451,-.330),(.017,.451,-.330),(.017,.505,-.330),(-.030,.532,-.330)],[(0,1,2,3)],amber)
outline=[(.014,.49,-.328)]+[(.014+.032*cos(a*pi/32),.49+.032*sin(a*pi/32),-.328) for a in range(33)]
panel('Half disc in green',outline,[tuple(range(len(outline)))],green)
# Working bench, book stack already present at front left.
for k,m in enumerate((dark,linen)):
    o=box('Cloth folio cover',(.132,.3315+k*.011,.099),(.095,.0018,.064),m)
    o.rotation_euler.z=math.radians(-8+13*k)
pot('Coaster',(.273,.320,.066),[(.030,0),(.031,.001),(.031,.003)],walnut)
pot('Thrown cup',(.273,.323,.066),[(.015,0),(.020,.004),(.024,.037),(.023,.040),(.020,.039),(.018,.009)],coffee)
rod('Pulled handle',[(.293,.355,.066),(.307,.356,.066),(.306,.337,.066),(.292,.334,.066)],.0031,coffee)
pot('Waisted vase',(.150,.320,-.155),[(.018,0),(.026,.011),(.027,.030),(.014,.049),(.011,.057),(.008,.058)],ceramic)
for k in range(4):
    a=k*2.399; x,z=.150,-.155; dx,dz=.041*cos(a),.028*sin(a)
    rod('Eucalyptus shoot',[(x,.373,z),(x+dx*.45,.417,z+dz*.45),(x+dx,.454+.009*cos(k),z+dz)],.0012,green)
    for l in range(1,5):
        t=l/5; cx=x+dx*t; cy=.379+.075*t; cz=z+dz*t
        for side in (-1,1):
            ex=cx+side*.013*cos(a+.7); ez=cz+side*.013*sin(a+.7)
            leaf=[(ex+.009*cos(j*pi/6),cy+.006*sin(j*pi/6),ez+.007*sin(j*pi/6)) for j in range(12)]
            panel('Silver dollar leaf',leaf,[tuple(range(12))],green)
pot('Walnut pencil beaker',(.415,.320,-.173),[(.016,0),(.017,.044),(.014,.047),(.012,.043),(.012,.007)],walnut)
for k in range(4):
    dx=.006*cos(2*k)
    rod('Graphite pencil',[(.414+dx,.35,-.174),(.414+dx*2,.392+.004*k,-.174+.003*k)],.0017,kraft)
box('Brass straightedge',(.418,.372,-.181),(.007,.06,.0013),brass)
pot('Washi roll',(.355,.320,.108),[(.019,0),(.019,.014),(.011,.014),(.011,0)],linen)
# Basket and low stool flank the notebook. Basket has an open mouth and interlaced rings.
bx,bz=.533,.277
pot('Inner basket wall',(bx,.012,bz),[(.028,0),(.041,.076),(.037,.076),(.025,.006)],kraft)
for j in range(12):
    h=.004+.006*j; rad=.028+.013*h/.076
    pts=[]
    for k in range(49):
        a=2*pi*k/48; r=rad+.0018*cos(a*12+j*pi)
        pts.append((bx+r*cos(a),.012+h+.001*sin(a*12),bz+r*sin(a)))
    rod('Woven willow course',pts,.0018,weave)
for k in range(2):
    o=pot('Rolled drawing paper',(bx-.012+k*.020,.024,bz),[(.009,0),(.010,.100+k*.015),(.007,.100+k*.015),(.007,.003)],linen if k else kraft)
    o.rotation_euler.y=.13 if k else -.17
sx,sz=-.255,.329
pot('Turned stool seat',(sx,.081,sz),[(.035,0),(.042,.003),(.042,.009),(.039,.012)],walnut)
for k in range(3):
    a=k*2*pi/3
    rod('Stool leg',[(sx+.029*cos(a),.016,sz+.029*sin(a)),(sx+.022*cos(a),.082,sz+.022*sin(a))],.0042,walnut)

# Preserve every original mechanism. Atlas stationary architecture and cabinet interiors
# together; exclude moving objects as occluders so their shadows can move at runtime.
new=[o for o in scene.objects if o not in base]
def select(items):
    bpy.ops.object.select_all(action='DESELECT')
    for o in items: o.select_set(True)
    bpy.context.view_layer.objects.active=items[0]
def uv_planar(o):
    uv=o.data.uv_layers.active or o.data.uv_layers.new()
    uv.name='UVMap'
    for f in o.data.polygons:
        axis=max(range(3),key=lambda a:abs(f.normal[a]))
        u,v=((1,2),(0,2),(0,1))[axis]
        for idx in f.loop_indices:
            p=o.matrix_world @ o.data.vertices[o.data.loops[idx].vertex_index].co
            uv.data[idx].uv=(p[u]*2.4,p[v]*2.4)
select(new); bpy.ops.object.convert(target='MESH')
for o in new:
    uv_planar(o)
for l in back.data.loops:
    back.data.uv_layers.active.data[l.index].uv=((0,0),(1,0),(1,1),(0,1))[l.vertex_index]
cycles()
scene.cycles.samples=64
bpy.ops.wm.save_as_mainfile(filepath=str(cache/'atelier-master.blend'))
select(new); bpy.ops.object.join()
addition=bpy.context.object; addition.name='C2_Atelier_Furnishings'
targets=[addition]+[o for o in base if o.type=='MESH' and o.name.startswith(('Back_Plaster','Left_Inset','Right_Inset','Floor_','Bench_Side','Workbench_Top','Drawer_Side','Chest_Side','Chest_Top','Drawer_Base','Back_Lower_Panel','Interest_Ledge','Under_Drawer_Rail','Reading_Plinth'))]
for o in targets:
    if o!=addition:
        o.data=o.data.copy()
        if o.name.startswith(('Floor_','Back_Plaster','Left_Inset','Right_Inset')): uv_planar(o)
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    uv=o.data.uv_layers.new(name='GalleryAO')
    o.data.uv_layers.active=uv
    for i,m in enumerate(o.data.materials):
        if not m.name.endswith(' | AO'):
            tagged=bpy.data.materials.get(m.name+' | AO') or m.copy()
            tagged.name=m.name+' | AO'
            o.data.materials[i]=tagged
select(targets)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=.0015,area_weight=.5)
bpy.ops.uv.pack_islands(rotate=True,margin=.002)
bpy.ops.object.mode_set(mode='OBJECT')
atlas=bpy.data.images.new('Cycles contact occlusion',width=1024,height=1024,alpha=False)
atlas.colorspace_settings.name='Non-Color'
mats={m for o in targets for m in o.data.materials}
group=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
group.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
for m in mats:
    t=m.node_tree
    uv=t.nodes.new('ShaderNodeUVMap'); uv.uv_map='GalleryAO'
    n=t.nodes.new('ShaderNodeTexImage'); n.image=atlas
    t.links.new(uv.outputs[0],n.inputs[0])
    output=t.nodes.new('ShaderNodeGroup'); output.node_tree=group
    t.links.new(n.outputs[0],output.inputs['Occlusion'])
    t.nodes.active=n
hidden=[]
def ancestry(o):
    while o:
        yield o
        o=o.parent
for o in base:
    if o in targets: continue
    if o.name=='Shadow_Sweep' or any(p.name in ('Drawer_Travel','Small_Drawer_Travel','Screen_Cloth','Screen_Hem','Calendar_Pivot','Notebook_Spine','Board_Left_Hinge','Board_Right_Hinge') for p in ancestry(o)):
        o.hide_render=True; hidden.append(o)
scene.render.bake.margin=3
bpy.ops.object.bake(type='AO',uv_layer='GalleryAO')
atlas.filepath_raw=str(cache/'contact.png'); atlas.file_format='PNG'; atlas.save(); atlas.pack()
for o in hidden: o.hide_render=False
for o in targets:
    o.data.uv_layers.active_index=0
    o.data.uv_layers[0].active_render=True
bpy.ops.export_scene.gltf(filepath=str(OUT/'room-v17.glb'),export_format='GLB',export_apply=True,
                          export_animations=False,export_yup=True,export_cameras=False,export_lights=False)
# glTF's occlusion strength is a scalar on the texture binding.
p=OUT/'room-v17.glb'; raw=p.read_bytes()
size=struct.unpack_from('<I',raw,12)[0]; doc=json.loads(raw[20:20+size])
bindings=[m['occlusionTexture'] for m in doc['materials'] if 'occlusionTexture' in m]
assert bindings and all(b.get('texCoord')==1 for b in bindings), bindings
for binding in bindings: binding['strength']=.74
chunk=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
chunk+=b' '*(-len(chunk)%4)
body=struct.pack('<I4s',len(chunk),b'JSON')+chunk+raw[20+size:]
p.write_bytes(struct.pack('<4sII',b'glTF',2,12+len(body))+body)
print('Atlas bindings:',len(bindings),'web bytes:',p.stat().st_size)

subprocess.run(['python','-X','utf8',str(HERE/'pack_gallery_room.py')],check=True)
