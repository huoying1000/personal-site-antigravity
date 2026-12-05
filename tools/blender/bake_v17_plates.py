"""Bake fixed environments and complete posters from the same Cycles scene and light rig.
Blender -b --python-exit-code 1 -P tools/blender/bake_v17_plates.py [-- --proof]
"""
import json
import math
import random
import sys
import time
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_v17_desk_assets import CACHE,OUT,QA,aim,cube,cycles,lamp,mesh,render,setup_camera,stroke,write
from v17_pbr_materials import surface

# azimuth from the west side towards the back of the desk, in Blender world coordinates.
# Times are the offline art direction; sampling times in V16 remain recorded separately.
STATES={
    'dawn':dict(time='07:00',sun=[-25,20,5100,2.3,3.4],sky=[8300,3.0],tungsten=0),
    'noon':dict(time='12:30',sun=[15,67,5650,3.4,2.1],sky=[7300,7.2],tungsten=0),
    'afternoon':dict(time='15:30',sun=[-42,34,4400,4.7,1.35],sky=[7800,1.45],tungsten=0),
    'dusk':dict(time='17:45',sun=[-14,16,3100,2.8,1.8],sky=[8400,1.05],tungsten=.3),
    'night':dict(time='22:00',sun=[-42,34,4400,0,1.35],sky=[9500,.76],tungsten=1),
}
SIZES={'wide':(2480,1334),'narrow':(1086,960)}
AIM=Vector((-.216,-.11,.025))

def kelvin(k):
    # Approximate Planckian display RGB, converted to linear primaries for both engines.
    t=k/100
    r=255 if t<=66 else 329.698727446*(t-60)**-.1332047592
    g=99.4708025861*math.log(t)-161.1195681661 if t<=66 else 288.1221695283*(t-60)**-.0755148492
    b=255 if t>=66 else 0 if t<=19 else 138.5177312231*math.log(t-10)-305.0447927307
    rgb=[min(255,max(0,n))/255 for n in (r,g,b)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb)

def three(vector):
    x,y,z=vector
    return [x,z,-y]

def gobo():
    """Physical sash and one asymmetric spray of pointed leaves on the sun side."""
    rng=random.Random(423)
    m=surface("Casement and leaf shadow cutters","342d23",.93)[0]
    az,alt=map(math.radians,(-42,34))
    direction=Vector((-math.cos(az)*math.cos(alt),math.sin(az)*math.cos(alt),math.sin(alt)))
    center=AIM+direction*.57
    u=Vector((0,0,1)).cross(direction).normalized()
    v=direction.cross(u).normalized()
    def pos(x,y):
        return center+u*x+v*y
    def quad(name,x0,y0,x1,y1):
        return mesh(name,[pos(x0,y0),pos(x1,y0),pos(x1,y1),pos(x0,y1)],[(0,1,2,3)],m)
    objects=[]
    for i in (-2,-1,0,1,2):
        x=i*.175+.069
        objects.append(quad("West casement | mullion",x-.004,-.43,x+.004,.43))
    # Outer window reveal deepens the far-left envelope and leaves the print in open light.
    objects.append(quad('West casement | outer reveal',-.51,-.41,-.134,.42))
    for y in (-.215,.025,.225):
        objects.append(quad("West casement | transom",-.52,y-.005,.52,y+.005))
    for j,(x,y,dx,dy) in enumerate([(-.29,-.15,.21,.22),(-.22,-.04,.11,.21),(.15,.15,.09,.16)]):
        mid=(x+.42*dx,y+.56*dy)
        objects.append(stroke("West casement | twig",[pos(x,y),pos(*mid),pos(x+dx,y+dy)],.0016,m))
        for i in range(13):
            t=i/12
            a=x+dx*t; b=y+dy*t
            handed=1 if i%2 else -1
            endx=a+handed*rng.uniform(.011,.031);endy=b+rng.uniform(.009,.027)
            w=.0035+rng.uniform(0,.003)
            verts=[pos(a,b),pos((a+endx)/2+w,(b+endy)/2-w),pos(endx,endy),pos((a+endx)/2-w,(b+endy)/2+w)]
            objects.append(mesh("West casement | cut leaf",verts,[(0,1,2,3)],m))
    for o in objects:
        o.visible_camera=False
        o.visible_glossy=False
        o.visible_diffuse=False
        o['offlineOnly']=True
    return dict(planeCenter=three(center),normal=three(direction),u=three(u),v=three(v),mullionPitch=.175,railWidths=[.008,.010],casterCount=len(objects))

def rig(key, profiles=STATES):
    c=profiles[key]
    bulb_k=c.get('bulbK',2650)
    for o in list(bpy.context.scene.objects):
        if o.type=='LIGHT':
            bpy.data.objects.remove(o,do_unlink=True)
    az,alt,temp,strength,angle=c['sun']
    a,h=math.radians(az),math.radians(alt)
    towards=Vector((-math.cos(a)*math.cos(h),math.sin(a)*math.cos(h),math.sin(h)))
    scene=bpy.context.scene
    world=.010 if key=='night' else .033 if key=='afternoon' else .076
    world=c.get('world',world)
    scene.world.color=(world*.78,world*.86,world)
    sun=lamp('Casement sun','SUN',AIM+towards,AIM,strength,kelvin(temp),0)
    sun.data.angle=math.radians(angle)
    temp_sky,sky_w=c['sky']
    rim=lamp('North window fill','AREA',(.12,.27,.48),(-.21,-.08,.025),sky_w,kelvin(temp_sky),.38)
    if c.get('portal',0):
        lamp('West window | broad diffuse sky','AREA',(-.51,.16,.44),(-.13,.18,.07),
             c['portal'],kelvin(temp_sky),.52)
    loc=(-.383,.108,.185)
    focus=(-.172,-.156,.023)
    spot=lamp('Tungsten pool','SPOT',loc,focus,17*c['tungsten'],kelvin(bulb_k),89)
    spot.data.spot_blend=.77
    bulb=lamp('Inner shade bounce','POINT',(-.383,.108,.202),focus,.65*c['tungsten'],kelvin(bulb_k),0)
    bulb.data.shadow_soft_size=.011
    shade=bpy.data.objects['Paper lamp shade'].active_material
    bs=shade.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(*kelvin(bulb_k+200),1)
    bs.inputs['Emission Strength'].default_value=.32*c['tungsten']
    if not shade.node_tree.nodes.get('Shade transmittance'):
        tr=shade.node_tree.nodes.new('ShaderNodeBsdfTranslucent')
        tr.name='Shade transmittance'
        tr.inputs['Color'].default_value=(.72,.39,.13,1)
        mix=shade.node_tree.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=.22
        links=shade.node_tree.links
        links.new(bs.outputs[0],mix.inputs[1]);links.new(tr.outputs[0],mix.inputs[2])
        links.new(mix.outputs[0],shade.node_tree.nodes.get('Material Output').inputs['Surface'])
    return dict(time=c['time'],sun=dict(type='directional',fromTarget=three(towards),kelvin=temp,
        rgbLinear=list(kelvin(temp)),irradiance=strength,angularDiameterDeg=angle,azimuthDeg=az,elevationDeg=alt),
        sky=dict(type='area',position=three(rim.location),target=three((-.21,-.08,.025)),diameterM=.38,watts=sky_w,kelvin=temp_sky,rgbLinear=list(kelvin(temp_sky))),
        lamp=dict(type='spot',position=three(loc),target=three(focus),fullAngleDeg=89,threeHalfAngleRad=math.radians(89)/2,
        edgeBlend=.77,watts=17*c['tungsten'],kelvin=bulb_k,rgbLinear=list(kelvin(bulb_k)),decay=2,bulbBounceWatts=.65*c['tungsten']),
        worldRgb=list(scene.world.color),vignette='physical beam falloff; no screen vignette',
        units='Cycles watts for local sources; directional irradiance W/m². Calibrate Three intensities against paired render patches.')

def export_casters(casters):
    """Keep baked window occluders available to the live paper shadow pass."""
    deps=bpy.context.evaluated_depsgraph_get()
    positions=[]
    for obj in bpy.context.scene.objects:
        if not obj.get("offlineOnly"):
            continue
        evaluated=obj.evaluated_get(deps)
        data=evaluated.to_mesh()
        try:
            data.calc_loop_triangles()
            for tri in data.loop_triangles:
                for index in tri.vertices:
                    positions.extend(round(v,6) for v in three(evaluated.matrix_world@data.vertices[index].co))
        finally:
            evaluated.to_mesh_clear()
    casters['positions']=positions

def write_lighting(path,data):
    # Store thousands of coordinates in rows of 18 to keep the light profiles readable.
    positions=data['casters'].pop('positions')
    try:
        encoded=json.dumps(data,ensure_ascii=False,indent=2)
        rows=['      '+json.dumps(positions[i:i+18],separators=(',',':'))[1:-1] for i in range(0,len(positions),18)]
        extra=',\n    "positions": [\n'+',\n'.join(rows)+'\n    ]'
        end=encoded.index('\n  }',encoded.index('"casters":'))
        path.write_text(encoded[:end]+extra+encoded[end:]+'\n',encoding='utf8',newline='\n')
    finally:
        data['casters']['positions']=positions

def main():
    proof='--proof' in sys.argv
    bpy.ops.wm.open_mainfile(filepath=str(CACHE/'desk-hero-book.blend'))
    cfg=json.loads((OUT/'layers-v17.json').read_text(encoding='utf8'))
    cycles()
    scene=bpy.context.scene
    scene.cycles.samples=24 if proof else 96
    scene.cycles.adaptive_threshold=.018
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.view_settings.exposure=0
    cast=gobo()
    export_casters(cast)
    if '--casters-only' in sys.argv:
        path=OUT/'lighting-v17.json'
        data=json.loads(path.read_text(encoding='utf8'))
        data['casters']=cast
        write_lighting(path,data)
        return
    heroes=[o for o in bpy.data.objects['Book_Pivot'].children_recursive if o.type in ('MESH','CURVE')]
    directory=CACHE/('light-proofs' if proof else 'light-masters')
    directory.mkdir(exist_ok=True)
    lighting={}
    frames=[]
    for key in STATES:
        lighting[key]=rig(key)
        for fit,sz in SIZES.items():
            setup_camera(cfg['views'],fit)
            w,h=(round(sz[0]/3),round(sz[1]/3)) if proof else sz
            for layer in (['poster'] if proof else ['plate','poster']):
                for o in heroes:o.hide_render=(layer=='plate')
                fname=f'{layer}-{key}-{fit}.png'
                start=time.monotonic()
                render(directory/fname,w,h)
                frames.append(dict(file=fname,width=w,height=h,seconds=round(time.monotonic()-start,3)))
    if not proof:
        setup_camera(cfg['views'],'wide');rig('afternoon')
        bpy.ops.wm.save_as_mainfile(filepath=str(CACHE/'desk-five-clocks.blend'))
        write_lighting(OUT/'lighting-v17.json',dict(version=1,workingSpace='linear sRGB',display='AgX - Medium High Contrast',exposureEV=0,
            worldAxes='Three.js Y up, metres',profiles=lighting,casters=cast,assets='plates/{plate|poster}-{profile}-{wide|narrow}.webp'))
        prefs=bpy.context.preferences.addons['cycles'].preferences
        write(QA/'11.4_渲染原值.json',dict(blender=bpy.app.version_string,renderEngine='Cycles',device=scene.cycles.device,
            devices=[d.name for d in prefs.devices if d.use],samples=scene.cycles.samples,denoiser=scene.cycles.denoiser,
            exposure=scene.view_settings.exposure,look=scene.view_settings.look,files=frames,hiddenOnPlate=len(heroes)))
if __name__=='__main__':main()
