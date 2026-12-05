"""Rebuild the bound book on the original imported pivots, then reopen desk-room-env.blend to roll back."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_v17_desk_assets import CACHE,OUT,QA,aim,cube,cycles,export,lighting,mesh,render,setup_camera,stroke
from v17_pbr_materials import surface,textile
from math import cos,sin,pi,radians

def attach(o,parent):
    o.parent=parent
    return o

def poly(name, vertices, mat, depth=0):
    points=[Vector(v) for v in vertices]
    faces=tessellate_polygon([points])
    o=mesh(name,vertices,faces,mat)
    if depth:
        m=o.modifiers.new("Cut stock thickness","SOLIDIFY")
        m.thickness=depth
        m.offset=0
    return o

def page_z(u):
    # Cubic Bezier elevation: pinched inner joint, broad crown, falling fore-edge.
    v=1-u
    return v**3*.0174+3*v*v*u*.033+3*v*u*u*.022+u**3*.0204

def leaf(side, level, mat):
    # Twenty-four gatherings on each side, a closed thin mesh with varied fore-edge.
    cols,rows=14,7
    verts=[];faces=[]
    for surface_index in (0,1):
        for j in range(rows+1):
            t=j/rows
            for i in range(cols+1):
                u=i/cols
                bias=.00030*sin(2.399*level+.7*j)+.00013*cos(1.27*level+1.6*j)
                x=side*(.0015+.192*u+bias*u**3)
                y=(t-.5)*.255+.00027*sin(level*.95+i*.8)*(abs(t-.5)*2)**4
                top=page_z(u)+.00028*sin(t*3.8+u*2)*u
                z=.00355+(top-.00355)*(level+.75)/24-surface_index*.00030
                verts.append((x,y,z))
    size=(cols+1)*(rows+1)
    def ix(i,j):return j*(cols+1)+i
    for j in range(rows):
        for i in range(cols):
            a=ix(i,j)
            q=(a,a+1,a+cols+2,a+cols+1)
            faces.extend([q,tuple(k+size for k in reversed(q))])
    perimeter=([ix(i,0) for i in range(cols+1)]+[ix(cols,j) for j in range(1,rows+1)]+
        [ix(i,rows) for i in range(cols-1,-1,-1)]+[ix(0,j) for j in range(rows-1,0,-1)])
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        faces.append((a,a+size,b+size,b))
    if side<0:faces=[tuple(reversed(f)) for f in faces]
    o=mesh(f"{'Left' if side<0 else 'Right'} deckle gathering {level+1:02d}",verts,faces,mat)
    for j in range(rows*cols):
        o.data.polygons[j*2].use_smooth=True
    return o

def ribbon(name,yoffset,xoffset,bend,mat):
    verts=[];faces=[]
    for j in range(25):
        t=j/24
        x=xoffset+bend*t*t+.003*sin(t*pi*1.5)
        y=yoffset-.113*t
        z=.0184*(1-t)**2+.0010
        for s in (-1,0,1):
            notch=.006 if j==24 and s==0 else 0
            verts.append((x+s*.0042,y+notch,z+.0004*(1-s*s)+.0013*sin(t*pi)*s))
        if j:
            for k in (0,1):
                a=(j-1)*3+k
                faces.append((a,a+3,a+4,a+1))
    o=mesh(name,verts,faces,mat)
    m=o.modifiers.new('Woven edge','SOLIDIFY')
    m.thickness=.00045
    return o

def print_stroke(name,points,radius,mat):
    """Flat ink on curved stock: a cut strip, with no invisible tubular subdivision."""
    verts=[];faces=[]
    for i,p in enumerate(points):
        tangent=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])
        across=Vector((-tangent.y,tangent.x,0)).normalized()*radius
        verts.extend([Vector(p)-across,Vector(p)+across])
        if i:
            k=i*2
            faces.append((k-2,k,k+1,k-1))
    return mesh(name,verts,faces,mat)

def etched_plate(book,ink,gold):
    # An original two-colour bookplate: ridgelines, setting sun, ruled border.
    def at(x,y,offset=.00020):
        u=(abs(x)-.0015)/.192
        t=y/.255+.5
        top=page_z(u)+.00028*sin(t*3.8+u*2)*u
        return (x,y,.00355+(top-.00355)*23.75/24+offset)
    for inset in (0,.0026):
        xa,xb=-.152+inset,-.053-inset
        ya,yb=-.037+inset,.077-inset
        for (x,y),(ex,ey) in [((xa,ya),(xb,ya)),((xb,ya),(xb,yb)),((xb,yb),(xa,yb)),((xa,yb),(xa,ya))]:
            pts=[at(x+(ex-x)*i/8,y+(ey-y)*i/8) for i in range(9)]
            attach(print_stroke('Bookplate | impressed border',pts,.00028,gold),book)
    for j in range(23):
        points=[]
        for i in range(26):
            u=i/25
            x=-.143+.081*u
            ridge=.029+.012*sin(u*5.2)+.005*sin(u*14.0+.5)+.009*(1-u)
            y=-.025+(ridge+.025)*(j/22)
            points.append(at(x,y))
        attach(print_stroke('Bookplate | engraved mountain',points,.00036,ink),book)
    for r in (.0083,.0096):
        pts=[at(-.084+r*cos(i*pi/16),.052+r*sin(i*pi/16)) for i in range(33)]
        attach(print_stroke('Bookplate | gilt solar disc',pts,.00031,gold),book)

def popup(hinge, materials):
    """Two open portals plus a separate cut silhouette; printed title stays accessible."""
    forest,honey,cream=materials
    mount=attach(cube("Popup | integral rear mounting leaf",(.024,.1005,.00115),(.115,.022,.0010),cream,.00055),hinge)
    nodes=[]
    for idx,(name,span,rise,y,z,mat) in enumerate([
        ('Popup back | portal',.052,.030,.103,.0031,forest),
        ('Popup middle | arch',.043,.024,.097,.0051,honey)]):
        # Semi-elliptical arch band with a real open centre and two continuous feet.
        verts=[];faces=[]
        for i in range(49):
            a=i*pi/48
            verts.extend([(span*cos(a),.003+rise*sin(a),0),((span-.0045)*cos(a),.003+(rise-.005)*sin(a),0)])
            if i:
                k=2*i
                faces.append((k-2,k,k+1,k-1))
        # Legs and sill form a single silhouette. Score folds land on real bosses.
        sill=.0026
        for a,b,y0,y1 in ((-span,-span+.0045,0,.004),(span-.0045,span,0,.004),
                            (-span,span,0,sill)):
            k=len(verts)
            verts.extend([(a,y0,0),(b,y0,0),(b,y1,0),(a,y1,0)])
            faces.append((k,k+1,k+2,k+3))
        # Within the large arch, tuck a small gabled pavilion with cut openings.
        if idx==0:
            for x in (-.019,-.004,.011):
                k=len(verts)
                verts.extend([(x,0,0),(x+.0016,0,0),(x+.0016,.013,0),(x,.013,0)])
                faces.append((k,k+1,k+2,k+3))
            k=len(verts)
            verts.extend([(-.024,.012,0),(.017,.012,0),(.015,.015,0),(-.002,.023,0),(-.020,.015,0)])
            faces.append(tuple(range(k,k+5)))
        o=mesh(name,verts,faces,mat)
        m=o.modifiers.new("Cardstock","SOLIDIFY");m.thickness=.00062
        o.location=(.024,y,z)
        nodes.append((o,9+idx*3,42+idx*4))
    outline=[(-.041,0),(.041,0),(.041,.004),(.026,.008),(.021,.006),(.010,.015),
             (.007,.012),(.002,.017),(-.009,.009),(-.022,.012),(-.036,.005),(-.041,.006)]
    o=poly('Popup front | crest',[(x,y,0) for x,y in outline],cream,.0007)
    o.location=(.024,.089,.0068)
    nodes.append((o,14,51))
    info=[]
    for o,rest,maximum in nodes:
        attach(o,hinge)
        # Each cut layer is glued to a separate scored mounting ledge across its foot.
        z=o.location.z
        width={'Popup back | portal':.105,'Popup middle | arch':.087,'Popup front | crest':.082}[o.name]
        attach(cube("Popup | laminated mounting score",(.024,o.location.y,(.0014+z)/2),
                    (width,.00175,z-.0013),o.data.materials[0],.00028),hinge)
        o.rotation_euler.x=radians(rest)
        info.append(dict(node=o.name,restDeg=rest,openDeg=maximum))
    # Two scored accordion feet. Shape keys export the folded and standing profiles to glTF.
    for sign in (-1,1):
        x=.024+sign*.036
        verts=[(x+w,y,z) for y,z in ((.086,.0014),(.092,.0058),(.098,.0029)) for w in (-.002,.002)]
        foot=mesh('Popup | V-fold foot '+str(sign),verts,[(0,1,3,2),(2,3,5,4)],honey)
        attach(foot,hinge)
        foot.shape_key_add(name='Folded')
        high=foot.shape_key_add(name='Raised')
        for k in (2,3): high.data[k].co.z+=.010
    return info

def pose(hinge,spec,angle):
    hinge.rotation_mode='XYZ'
    hinge.rotation_euler.x=radians(angle)
    t=min(1,max(0,angle/65))
    for item in spec:
        bpy.data.objects[item['node']].rotation_euler.x=radians(item['restDeg']+(item['openDeg']-item['restDeg'])*t)
    for o in hinge.children:
        keys=getattr(o.data,'shape_keys',None)
        if keys:keys.key_blocks['Raised'].value=t
    bpy.context.view_layer.update()

def main():
    bpy.ops.wm.open_mainfile(filepath=str(CACHE/'desk-room-env.blend'))
    # Always take the environment metadata from this 11.2 blend's companion source,
    # including its stable static names. The book list is recomputed on every build.
    cfg=json.loads((OUT/'layers-v17.json').read_text(encoding='utf8'))
    book=bpy.data.objects['Book_Pivot'];hinge=bpy.data.objects['P110_Card_Hinge']
    retained={'P110_Card_Hinge','P110_Print','P110_Title','Illustrated card geometry'}
    for o in list(book.children_recursive):
        if o.name not in retained:
            bpy.data.objects.remove(o,do_unlink=True)
    moss=textile("Pine linen | bookcloth",'283d30')
    shadow=surface('French groove | dark umber','292d21',.76)[0]
    brass=surface('Brushed gilt corners','ae8d53',.32,.89)[0]
    paper=[surface('Rag stock | '+str(i),hue,.83)[0] for i,hue in enumerate(('dfd4b8','e8dfc9','d6c9ac','e4dbc6'))]
    cotton=surface('Ivory cotton face','eee4cc',.79)[0]
    ink=surface('Linocut | spruce','263b30',.75)[0]
    gold=surface('Linocut | antique ochre','99784c',.74)[0]
    rose=surface('Folded ochre card','b8824f',.74)[0]
    pine=surface('Folded spruce card','486656',.81)[0]
    pale=surface('Cut-paper ridge','f1dfb4',.8)[0]
    for sign in (-1,1):
        attach(cube("Linen cover",(.102*sign,0,.0016),(.192,.274,.0032),moss,.0013),book)
        attach(cube("French groove",(.009*sign,0,.00335),(.00165,.269,.00055),shadow,.00025),book)
        for end in (-1,1):
            x,y=.198*sign,.137*end
            brasscorner=poly("Brass corner guard",[(x,y,.00345),(x-sign*.019,y,.00345),(x,y-end*.019,.00345)],brass,.00046)
            attach(brasscorner,book)
        for i in range(24):
            attach(leaf(sign,i,cotton if i==23 else paper[i%4]),book)
    # Rounded cloth spine in oriented cross-section, exposed at both head and tail.
    verts=[];faces=[]
    for y in (-.1385,.1385):
        for i in range(36):
            a=i*2*pi/36
            verts.append((.0098*cos(a),y,.0059+.0057*sin(a)))
    for i in range(36):
        j=(i+1)%36
        faces.append((i,j,j+36,i+36))
    faces.extend([tuple(reversed(range(36))),tuple(range(36,72))])
    attach(mesh('Linen spine | rounded binding',verts,faces,moss),book)
    etched_plate(book,ink,gold)
    attach(ribbon('Ribbon_Bookmark_Primary',-.092,-.001,-.032,textile('Garnet woven silk','873e32')),book)
    attach(ribbon('Ribbon_Bookmark_Secondary',-.093,.005,.027,textile('Flax woven silk','ad8955')),book)
    card=bpy.data.objects['Illustrated card geometry']
    for slot in card.material_slots:slot.material=pale
    attach(cube('Stationary crease support',(.112,-.049,.0255),(.096,.0026,.0066),paper[2],.0005),book)
    spec=popup(hinge,(pine,rose,pale))
    cfg['bookNodes']=[o.name for o in book.children_recursive if o.type in ('MESH','CURVE')]
    cfg['popup']={'axis':'local +X','maxHingeDeg':65,'layers':spec,'feetMorph':'Raised','sampleAnglesDeg':[0,12,25.8,32,43,65]}
    cfg['source']['book']='V17 handmade geometry, approved P110 print and title preserved from v14/desk.glb'
    pose(hinge,spec,0)
    cycles();lighting(False)
    setup_camera(cfg['views'],'wide')
    export(cfg)
    bpy.ops.wm.save_as_mainfile(filepath=str(CACHE/'desk-hero-book.blend'))
    cam=bpy.context.scene.camera
    for angle,name,pos,target in [(0,'closeup_day',(-.129,-.50,.238),(-.218,-.126,.016)),(32,'popup_angle',(.040,-.387,.233),(-.138,-.109,.051))]:
        pose(hinge,spec,angle)
        cam.location=pos;aim(cam,target);cam.data.lens=40
        render(QA/f'11_3_book_{name}.png',1440,900)

if __name__=='__main__':
    main()
