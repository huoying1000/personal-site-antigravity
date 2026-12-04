"""Original gallery still life. Coordinates in metres, Z up. Offline-only collection."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_v17_desk_assets import cube, mesh, stroke, turned
from v17_pbr_materials import surface, textile, wood


def mineral(name, hue, rough, depth):
    mat, bs = surface(name, hue, rough)
    tree = mat.node_tree
    noise = tree.nodes.new('ShaderNodeTexNoise')
    coord = tree.nodes.new('ShaderNodeTexCoord')
    tree.links.new(coord.outputs['Object'], noise.inputs['Vector'])
    noise.inputs['Scale'].default_value = 740
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = depth
    bump.inputs['Strength'].default_value = .22
    tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    tree.links.new(bump.outputs[0], bs.inputs['Normal'])
    return mat


def sheer(mat, fraction):
    tree = mat.node_tree
    mix = tree.nodes.new('ShaderNodeMixShader')
    trans = tree.nodes.new('ShaderNodeBsdfTranslucent')
    trans.inputs['Color'].default_value = mat.diffuse_color
    mix.inputs[0].default_value = fraction
    tree.links.new(tree.nodes.get('Principled BSDF').outputs[0], mix.inputs[1])
    tree.links.new(trans.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes.get('Material Output').inputs['Surface'])
    return mat


def build_gallery():
    initial = set(bpy.context.scene.objects)
    plaster = mineral('Gallery | hand-trowelled limestone','d9d1c3',.86,.00019)
    wall = bpy.data.objects['Back wall']
    wall.data.materials[0] = plaster
    walnut = wood()
    oat = textile('Gallery | oatmeal buckram','b9ab91')
    navy = textile('Gallery | ink blue buckram','37444a')
    cotton = surface('Gallery | cotton rag','e6dac1',.89)[0]
    bronze = surface('Gallery | brushed brass','b49a62',.34,.84)[0]
    ochre = surface('Gallery | burnt sienna ink','ad623e',.9)[0]
    ink = surface('Gallery | forest ink','364a42',.92)[0]
    seam = surface('Gallery | recessed joint','857e71',.92)[0]
    # A thin plaster facing on either side of a recessed shadow gap.
    for x0,x1 in [(-1.5,.23),(.232,1.5)]:
        cube('Plaster panel',(0.5*(x0+x1),.391,.38),(x1-x0,.002,.76),plaster,.0004)
    cube('Recess | vertical',(.231,.3915,.38),(.002,.0005,.76),seam,0)

    linen = sheer(textile('Gallery | unbleached sheer','eee9dc'),.62)
    verts=[]; faces=[]
    for row in range(13):
        t=row/12
        for col in range(45):
            u=col/44
            x=-.549+.115*u+.015*t*u+.003*math.sin(t*3+u*2)
            y=.318+.008*math.sin(8*math.pi*u+.25*t)*(1+.3*t)
            z=.401-t*(.265+.004*math.cos(u*8*math.pi))
            verts.append((x,y,z))
            if row and col:
                i=len(verts)-1
                faces.append((i-46,i-45,i,i-1))
    curtain=mesh('Linen | gathered sheer',verts,faces,linen)
    curtain['mask']='curtain'
    for poly in curtain.data.polygons: poly.use_smooth=True

    # Low-relief original letterpress composition on a cotton mount.
    px,py,pz=.015,.387,.167
    frame=bpy.data.objects.new('Print | suspended frame',None)
    bpy.context.collection.objects.link(frame)
    frame.location=(px,py,pz)
    frame.rotation_euler.y=math.radians(-2)
    def mounted(o):
        o.parent=frame
        return o
    mounted(cube('Print | mount',(0,-.001,0),(.131,.002,.159),cotton))
    for s in (-1,1):
        mounted(cube('Print | walnut stile',(s*.067,-.002,0),(.004,.007,.166),walnut))
        mounted(cube('Print | walnut rail',(0,-.002,s*.081),(.131,.007,.004),walnut))
    def shape(name,points,mat):
        return mounted(mesh(name,[(x,-.0022,z) for x,z in points],[tuple(range(len(points)))],mat))
    shape('Linocut | terracotta sun',[(.024+.015*math.cos(i*.1),.030+.015*math.sin(i*.1)) for i in range(63)],ochre)
    shape('Linocut | cloister',[(-.048,-.048),(.010,-.048),(.010,.033)]+
          [(-.019+.029*math.cos(i*math.pi/30),.033+.029*math.sin(i*math.pi/30)) for i in range(1,31)],ink)
    for j in range(6):
        mounted(cube('Linocut | engraved reed',(.028,-.0023,-.036+j*.004),(.038-j*.003,.0001,.00085),ochre,0))
    for i in range(2):
        x=.109+i*.016; z=.104-i*.041
        verts=[(x-.022,.389,z+.016),(x+.023,.389,z+.018),(x+.021,.386,z-.014),(x+.010,.382,z-.018),(x-.021,.387,z-.015)]
        mesh('Postcard | deckle edge',verts,[(0,1,2,3,4)],cotton)
        stroke('Postcard | landscape line',[(x-.015,.385,z-.002),(x-.007,.385,z+.005),(x+.010,.385,z-.004)],.00075,ochre if i else ink)
        cube('Postcard | hinge tape',(x,.387,z+.015),(.012,.003,.007),oat,.0002)

    clay=mineral('Gallery | ash stoneware','ad9c83',.86,.00029)
    glaze=surface('Gallery | tenmoku glaze','40392e',.24)[0]
    vx,vy=.070,.246
    turned('Vase | hollow ash stoneware',(vx,vy,0),[(.018,0),(.022,.003),(.030,.022),(.031,.042),(.026,.055),(.014,.067),(.012,.080),(.009,.081),(.009,.069),(.018,.047),(.016,.010)],clay)
    start=Vector((vx,vy,.071)); tip=Vector((vx+.068,vy+.014,.211))
    twig=surface('Dried eucalyptus | bark','6c6951',.86)[0]
    leaf=sheer(surface('Dried eucalyptus | sage','808976',.84)[0],.28)
    def path(t):
        return start.lerp(tip,t)+Vector((-.009*math.sin(t*math.pi),-.008*math.sin(2*t),.006*math.sin(2*t)))
    stroke('Eucalyptus | main stem',[path(t) for t in (0,.32,.64,1)],.00115,twig)
    for j in range(8):
        t=.13+j*.108
        d=1 if j%2 else -1
        origin=path(t); mid=origin+Vector((d*.013,-.003,.009))
        stroke('Eucalyptus | petiole',[origin,mid],.00055,twig)
        axis=Vector((d*.017,-.004,.014)); side=Vector((.003,.005,-d*.005))
        c=mid+axis*.5
        verts=[mid,c-side*.88,mid+axis*.86-side*.56,mid+axis,mid+axis*.86+side*.56,c+side*.88,c+Vector((0,-.0016,0))]
        o=mesh('Eucalyptus | folded dry leaf',verts,[(i,(i+1)%6,6) for i in range(6)],leaf)
        o['mask']='leaf'

    # Bound volumes sit on their boards, with a closed fore-edge between covers.
    for j,(x,y,z,a,case) in enumerate([(-.327,.222,0,-8,navy),(-.324,.223,.017,4,oat)]):
        group=bpy.data.objects.new('Art edition | cloth case',None)
        bpy.context.collection.objects.link(group)
        group.location=(x,y,z);group.rotation_euler.z=math.radians(a)
        for name,loc,size,m in [('lower board',(0,0,.001),(.118,.078,.002),case),
                ('text block',(.001,0,.0085),(.114,.074,.013),cotton),
                ('upper board',(0,0,.016),(.118,.078,.002),case),
                ('cloth joint',(-.058,0,.0085),(.003,.078,.016),case)]:
            cube('Edition | '+name,loc,size,m,.0006).parent=group
        for k in range(2):
            cube('Edition | foil rule',(-.015,.014-k*.006,.0171),(.055-k*.014,.0008,.00015),bronze,.0001).parent=group
    cx,cy=-.287,.127
    turned('Cup | walnut coaster',(cx,cy,0),[(.025,0),(.027,.001),(.027,.003)],walnut)
    cup=turned('Cup | wheel thrown',(cx,cy,.003),[(.012,0),(.013,.002),(.020,.025),(.0205,.031),(.0195,.032),(.018,.031),(.017,.023),(.010,.004)],glaze)
    cup['mask']='cup'
    rx,ry=.089,.055
    ruler=cube('Architect scale | brass',(rx,ry,.001),(.121,.012,.002),bronze,.00055)
    ruler.rotation_euler.z=.15
    for k in range(41):
        tick=cube('Scale | incised measure',(-.055+k*.00275,.004 if k%5 else .0028,.00104),
             (.00026,.0032 if k%5 else .0056,.00008),ink,0)
        tick.parent=ruler
    collection=bpy.data.collections.new('Gate A2 | fixed gallery, bake only')
    bpy.context.scene.collection.children.link(collection)
    for o in set(bpy.context.scene.objects)-initial:
        for source in list(o.users_collection): source.objects.unlink(o)
        collection.objects.link(o)
    return collection
