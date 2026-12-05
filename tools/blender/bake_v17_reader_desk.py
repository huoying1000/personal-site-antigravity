"""Rebuild the overhead camera, still life and seven optical plates. Run in Blender."""
import sys
from pathlib import Path
from math import cos, sin, pi, radians
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_v17_desk_assets import (CACHE, QA, aim, cube, cycles, lamp, mesh, render,
                                   stroke, surface, textile, turned, wood, write)
from v17_pbr_materials import color

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("Studio bounce")
cycles()
scene.cycles.samples = 32
scene.unit_settings.system = 'METRIC'
scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
bpy.ops.object.camera_add(location=(0, -1.4*sin(radians(10)), 1.4*cos(radians(10))))
cam = scene.camera = bpy.context.object
aim(cam, (0,0,0))
cam.data.lens = 42
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 1.4
cam.data.dof.aperture_fstop = 2.8
cam.data.dof.aperture_blades = 9
bpy.context.view_layer.update()
def position(u,v,z=0):
    # Intersect a frame ray with the horizontal support at the chosen height.
    ray = cam.rotation_euler.to_matrix() @ Vector(((u-.5)*36/42,(.5-v)*22.5/42,-1))
    return cam.location + ray*((z-cam.location.z)/ray.z)

def mat(name, hue, rough=.5, metallic=0):
    return surface(name,hue,rough,metallic)[0]

walnut = wood()
rough = next(n for n in walnut.node_tree.nodes if n.type=='MAP_RANGE')
rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = .34,.48
cube("Quarter-sawn walnut", (0,0,-.022),(2,1.25,.044),walnut,.004)
brass = mat("Brushed brass","ae8845",.29,.85)
cotton = mat("Warm deckled stock","dbd1bb",.91)
dark = mat("Engraved marks","584538",.82)
shade = textile("Knife pleated linen","e6d5ae",True)
turned("Lamp foot", position(.048,.118),[(.056,0),(.062,.006),(.055,.012),(.028,.019)],brass)
base = position(.048,.118,.018)
top = position(.069,.083,.16)
stroke("Gooseneck", [base,base+Vector((-.013,0,.085)),top+Vector((-.030,.004,.034)),top],.004,brass)
turned("Pleated shade", top,[(.068,0),(.069,.003),(.034,.071),(.033,.072),(.028,.070),(.065,.002)],shade,288,.033)
knob = top+Vector((0,0,.072))
turned("Finial",knob,[(.011,0),(.011,.003),(.004,.011)],brass)
oat = textile("Oat linen","b8a78a")
indigo = textile("Indigo linen","495666")
for row,(u,v,z,a,cover) in enumerate([(.014,.87,0,-5,indigo),(.012,.855,.024,7,oat)]):
    p = position(u,v,z)
    for label,dz,thick,material,margin in [('board',.0018,.0036,cover,.004),('leaves',.0115,.016,cotton,0),('case',.021,.0036,cover,.004)]:
        o=cube(f"Folio {row} {label}",p+Vector((0,0,dz)),(.120+margin,.124+margin,thick),material)
        o.rotation_euler.z=radians(a)
cup = position(.09,.86)
turned("Turned coaster",cup,[(.044,0),(.046,.002),(.045,.005)],walnut)
turned("Foot ring and thrown cup",cup,[(.022,.005),(.027,.006),(.031,.011),(.038,.056),(.038,.059),(.035,.060),(.034,.055),(.026,.014),(.002,.013)],mat("Charcoal stoneware","2c2926",.83))
turned("Tea meniscus",cup,[(.032,.044),(.034,.045)],mat("Tea","49301d",.15))
pen = position(.963,.25,.004)
o=turned("Brass fountain pen",pen,[(.001,0),(.003,.012),(.004,.016),(.004,.071),(.003,.078)],brass)
o.rotation_euler=(radians(85),radians(-9),radians(18))
p=position(.918,.19,.003)
rule=cube("Machinist rule",p,(.016,.139,.003),brass)
rule.rotation_euler.z=radians(8)
for i in range(33):
    tick=cube("Etched graduation",(0,0,0),(.006 if i%4==0 else .003,.00065,.00025),dark,.0001)
    tick.parent=rule
    tick.location=(.0043,(i-16)*.004,.00155)
p=position(.953,.10)
glass,bs=surface("Bottle green glass","173a32",.18)
bs.inputs['Transmission Weight'].default_value=.34
turned("Faceted ink well",p,[(.022,0),(.025,.004),(.025,.033),(.016,.038),(.014,.051)],glass,12)
turned("Bottle closure",p,[(.016,.047),(.016,.059),(.014,.061)],brass,40)
leaf = mat("Dried eucalyptus","708274",.73)
vein = mat("Leaf midrib","89917b",.78)
stem=mat("Woody twig","675443",.75)
twig=[position(.89+.11*i/5,.22-.25*i/5,.041+.012*i/5) for i in range(6)]
stroke("Cut spray",twig,.0018,stem)
leaf_objs=[]
for i in range(9):
    t=(i+.3)/10
    p=twig[0].lerp(twig[-1],t)
    side=(-1)**i
    tip=p+Vector((side*.019,.017,.006))
    mid=(p+tip)/2
    sidevec=Vector((-.010,side*.010,0))
    outline=[mid+(tip-p)*.5*cos(2*pi*j/24)+sidevec*sin(2*pi*j/24) for j in range(24)]
    crest=mid+Vector((0,0,.0024))
    leaf_objs.append(mesh("Eucalyptus blade",outline+[crest],[(j,(j+1)%24,24) for j in range(24)],leaf))
    stroke("Raised vein",[p,crest,tip],.00033,vein)
p=position(.965,.865,.0025)
card=cube("Cotton postcard",p,(.130,.090,.0013),cotton,.0004)
card.rotation_euler=(radians(3),0,radians(-9))
# Lowest corner rests on the desk.
card.location.z=.0031
for i in range(5):
    o=stroke("Printed blind arch",[(.020*cos(t*pi/12),.016*sin(t*pi/12)-.003*i,.0008) for t in range(13)],.00036,dark)
    o.parent=card
seal=position(.936,.872,.006)
wax=mat("Vermilion wax","8c2d23",.39)
turned("Pressed seal",seal,[(.016,0),(.017,.001),(.016,.003),(.014,.004),(.013,.0028)],wax)
stroke("Wax monogram",[seal+Vector((x,y,.0036)) for x,y in [(-.008,-.005),(-.003,.005),(0,-.002),(.004,.006),(.008,-.004)]],.00065,wax)
cord=mat("Natural flax","a6906e",.89)
p=position(.933,.941,.004)
for strand in range(3):
    pts=[]
    for i in range(75):
        t=i/74
        a=t*20*pi+strand*2*pi/3
        pts.append(p+Vector((.087*t,.008*sin(2.8*pi*t)+.00065*cos(a),.00065*sin(a))))
    stroke("Twisted linen strand",pts,.00065,cord)

# sky energy, solar kelvin and energy, altitude, direction, lamp fraction, lamp K
profiles={
    'predawn':(5,8000,.15,13,-35,.28,2700),'morning':(13,5200,2.2,24,-40,0,2700),
    'noon':(20,5800,2.6,68,-25,0,2700),'afternoon':(14,4500,3.1,35,30,0,2700),
    'dusk':(7,3100,1.65,14,45,.50,2650),'night':(2,8000,0,25,-40,1,2650),
    'late_night':(.9,10000,.05,25,-40,.62,2300)}
def blackbody(data,k):
    data.use_nodes=True
    b=data.node_tree.nodes.new('ShaderNodeBlackbody')
    b.inputs[0].default_value=k
    data.node_tree.links.new(b.outputs[0],data.node_tree.nodes.get('Emission').inputs['Color'])

out=CACHE/'reader-desk'
out.mkdir(exist_ok=True)
scene.world.color=(.055,.061,.075)
for name,(sky,k,sunpower,alt,az,fraction,lamp_k) in profiles.items():
    for o in list(scene.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o,do_unlink=True)
    sky_lamp=lamp("North window",'AREA',(.36,.41,.8),(0,0,0),sky,(.65,.79,1),.9)
    sky_lamp.visible_glossy=False
    s=lamp("Raking daylight",'SUN',(cos(radians(az)),sin(radians(az)),0),(0,0,0),sunpower,(1,1,1),1)
    s.location.z=__import__('math').tan(radians(alt))
    aim(s,(0,0,0))
    s.data.angle=radians(4.5)
    blackbody(s.data,k)
    spot=lamp("Diffuse linen pool",'SPOT',top-Vector((0,0,.004)),position(.40,.45),fraction*64,(1,1,1),103)
    spot.data.shadow_soft_size=.027
    blackbody(spot.data,lamp_k)
    sh=shade.node_tree.nodes.get("Principled BSDF")
    sh.inputs['Emission Color'].default_value=color("ffc98a")
    sh.inputs['Emission Strength'].default_value=fraction*.7
    if name=='afternoon': bpy.ops.wm.save_as_mainfile(filepath=str(out/'reader-desk.blend'))
    render(out/(name+'.png'),1600,1000)
def uv(p):
    a=world_to_camera_view(scene,cam,Vector(p))
    return [a.x,1-a.y]
write(out/'mask-anchors.json',dict(cup=uv(cup+Vector((0,0,.06))),lamp=uv(top),leaves=[[uv(v.co) for v in o.data.vertices[:-1]] for o in leaf_objs]))
write(QA/'GateB2'/'reader-rig.json',dict(camera=dict(depression=80,lens=42,aperture=2.8,focusM=1.4),
    profiles=profiles,samples=scene.cycles.samples,device=scene.cycles.device,transform=scene.view_settings.view_transform,blender=bpy.app.version_string))
