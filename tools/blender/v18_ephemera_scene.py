"""Build the same paper geometry for transparent assets, the desk and macro proofs."""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

from v18_curated_review import aim, light, material, setup, slab, texture

ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT / "site/public/v18/curated/textures"
sys.path.insert(0, str(ROOT / "tools/aigc"))
from ephemera_design import edge_rows, hole_centres, pigment, ticket


def paper(slot, maskfile, style, seed):
    mat, bs = material(slot, (.75, .70, .61), .72)
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    uv = nodes.new("ShaderNodeTexCoord").outputs["UV"]
    mask = texture(mat, maskfile, True)
    mask.extension = "CLIP"
    link(uv, mask.inputs["Vector"])
    raw = texture(mat, MAPS / f"{slot}-color-1024.webp")
    ink = nodes.new("ShaderNodeMixRGB")
    _, shade, strength, dropout = pigment(style, seed)
    # Reflectance falls exponentially with pigment loading.
    channels = [int(shade[i:i+2], 16)/255 for i in (1, 3, 5)]
    ink.inputs[2].default_value = (*[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
                                     ** (2.15*strength) for c in channels], 1)
    link(raw.outputs["Color"], ink.inputs[1])
    spread = nodes.new("ShaderNodeMapRange")
    spread.inputs["From Min"].default_value = .04
    spread.inputs["From Max"].default_value = .60
    link(mask.outputs["Color"], spread.inputs[0])
    coverage = spread.outputs[0]
    if style == "bookplate":
        noise = nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value = 420
        noise.inputs["W"].default_value = seed/29
        link(uv, noise.inputs["Vector"])
        # Fine pinholes interrupt the printed ink. They do not erase the die.
        dry = nodes.new("ShaderNodeMapRange")
        dry.inputs["From Min"].default_value = .5 - dropout*.28
        dry.inputs["From Max"].default_value = .5 - dropout*.28 + .016
        dry.inputs["To Min"].default_value = .93
        link(noise.outputs["Fac"], dry.inputs[0])
        multiply = nodes.new("ShaderNodeMath")
        multiply.operation = "MULTIPLY"
        link(coverage, multiply.inputs[0])
        link(dry.outputs[0], multiply.inputs[1])
        coverage = multiply.outputs[0]
    link(coverage, ink.inputs[0])
    link(ink.outputs[0], bs.inputs["Base Color"])
    sheen = nodes.new("ShaderNodeMapRange")
    sheen.inputs["To Min"].default_value = .22
    sheen.inputs["To Max"].default_value = 0
    link(coverage, sheen.inputs[0])
    link(sheen.outputs[0], bs.inputs["Specular IOR Level"])
    rough = texture(mat, MAPS / f"{slot}-rough-1024.webp", True)
    limit = nodes.new("ShaderNodeMath")
    limit.operation = "MAXIMUM"
    limit.inputs[1].default_value = .60
    link(rough.outputs["Color"], limit.inputs[0])
    link(limit.outputs[0], bs.inputs["Roughness"])
    normal = texture(mat, MAPS / f"{slot}-normal-1024.webp", True)
    norm = nodes.new("ShaderNodeNormalMap")
    norm.inputs["Strength"].default_value = .25
    link(normal.outputs["Color"], norm.inputs["Color"])
    link(norm.outputs["Normal"], bs.inputs["Normal"])
    return mat, mask.image


def mesh(name, points, faces, width, height, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    data.update()
    uv = data.uv_layers.new()
    for poly in data.polygons:
        for i in poly.loop_indices:
            x,y,_ = points[data.loops[i].vertex_index]
            uv.data[i].uv = (.5+x/width, .5+y/height)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def impressed_sheet(width, height, depth, mask, bookplate, seed):
    sx,sy = (320,416) if bookplate else (80,48)
    pixels = list(mask.pixels) if bookplate else None
    iw,ih = mask.size
    points = []
    for j in range(sy+1):
        v = j/sy
        for i in range(sx+1):
            u = i/sx
            x,y,z = (u-.5)*width,(v-.5)*height,depth
            if bookplate:
                k = 4*(round(v*(ih-1))*iw+round(u*(iw-1)))
                z -= .00008*min(1,pixels[k]*1.5)
                if i in (0,sx):
                    x += .000075*math.sin(j*2.27+seed) + .00004*math.sin(j*.93)
                if j in (0,sy):
                    y += .000073*math.sin(i*2.18+seed) + .000047*math.sin(i*.85)
            points.append((x,y,z))
    faces = [(k,k+1,k+sx+2,k+sx+1) for y in range(sy) for x in range(sx) for k in (y*(sx+1)+x,)]
    return points,faces


def perforated_sheet(spec, depth):
    w,h,r = spec["width"],spec["height"],spec["radius"]
    edges = edge_rows(spec)
    centres = hole_centres(spec)
    rows = {y for y,_,_ in edges}
    for centre in centres:
        rows.update(centre-r*math.cos(i*math.pi/12) for i in range(13))
    points, faces, previous = [], [], None
    for y in sorted(rows):
        for (y0,l0,r0),(y1,l1,r1) in zip(edges,edges[1:]):
            if y0 <= y <= y1:
                f = (y-y0)/(y1-y0)
                left,right = l0+(l1-l0)*f,r0+(r1-r0)*f
                break
        dy = min(abs(y-c) for c in centres)
        half = math.sqrt(max(0,r*r-dy*dy)) if dy < r-1e-8 else 0
        row = []
        for x in (left, spec["tear"]-half, spec["tear"]+half, right):
            point = ((x-w/2)/1000,(h/2-y)/1000,depth)
            if points and point==points[-1]:
                row.append(len(points)-1)
            else:
                row.append(len(points))
                points.append(point)
        if previous is not None:
            for col in (0,2):
                faces.append(tuple(dict.fromkeys((previous[col+1],previous[col],row[col],row[col+1]))))
        previous = row
    return points,faces


def place_piece(style, maskfile, seed, position=(0,0,0), rotation=0):
    if style=="ticket":
        spec=ticket(seed)
        width,height,depth,slot=spec["width"]/1000,spec["height"]/1000,.0003,"kraft"
    elif style=="bookplate":
        width,height,depth,slot=.100,.130,.0004,"paper-cotton"
    else:
        width,height,depth,slot=.160,.095,.00035,"paper-cotton"
    mat,mask=paper(slot,maskfile,style,seed)
    if style=="ticket":
        points,faces=perforated_sheet(spec,depth)
    else:
        points,faces=impressed_sheet(width,height,depth,mask,style=="bookplate",seed)
    obj=mesh(style,points,faces,width,height,mat)
    solid=obj.modifiers.new("Paper thickness","SOLIDIFY")
    solid.thickness=depth
    obj.location=position
    obj.rotation_euler.z=rotation
    if style=="postmark":
        edge,_=material("Envelope fold paper",(.56,.49,.41),.78)
        for side in (-1,1):
            seam=slab("Envelope flap",(0,0,0),(.048,.00019,.000055),edge)
            seam.parent=obj
            seam.location=(side*.054,-.027,depth+.000015)
            seam.rotation_euler.z=side*.54
    return obj


def configure(width, height, seed, transparent):
    scene=setup(width,height)
    bpy.context.preferences.filepaths.temporary_directory=os.environ["V18_BLENDER_TEMP"]
    scene.cycles.device="CPU"
    scene.cycles.seed=seed
    scene.cycles.samples=28 if transparent else 36
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.denoiser="OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu=False
    scene.render.dither_intensity=0
    scene.render.threads_mode="FIXED"
    scene.render.threads=5
    scene.render.use_stamp=False
    scene.render.film_transparent=transparent
    scene.render.image_settings.color_mode="RGBA" if transparent else "RGB"
    scene.view_settings.view_transform="Standard"
    scene.view_settings.exposure=-.65
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.24
    return scene


def window(target, distance, watts, size):
    # Exact 35 degree elevation measured from the face of the paper.
    x,y=-.74*distance,-math.sqrt(1-.74**2)*distance
    z=distance*math.tan(math.radians(35))
    light("Afternoon window 5200 K",(target[0]+x,target[1]+y,target[2]+z),target,watts,size)
    key=next(obj for obj in bpy.context.scene.objects if obj.name=="Afternoon window 5200 K")
    key.data.use_nodes=True
    blackbody=key.data.node_tree.nodes.new("ShaderNodeBlackbody")
    blackbody.inputs["Temperature"].default_value=5200
    emission=next(node for node in key.data.node_tree.nodes if node.type=="EMISSION")
    key.data.node_tree.links.new(blackbody.outputs[0],emission.inputs["Color"])
    return key


def shot(scene, location, target, lens, ortho=None):
    bpy.ops.object.camera_add(location=location)
    camera=bpy.context.object
    camera.data.lens=lens
    camera.data.sensor_width=36
    if ortho is not None:
        camera.data.type="ORTHO"
        camera.data.ortho_scale=ortho
    aim(camera,target)
    scene.camera=camera
    return camera


def write_frame(scene,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath=str(out)
    bpy.ops.render.render(write_still=True)


def create(style,maskfile,out,seed):
    scene=configure(620,800,seed,True) if style=="bookplate" else configure(800,500,seed,True)
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Very High Contrast"
    scene.view_settings.exposure=-.60 if style=="ticket" else -1.58
    scene.cycles.samples=64
    place_piece(style,maskfile,seed)
    window((0,0,0),.52,10.6,.43)
    scale={"bookplate":.86,"postmark":.96,"ticket":.77}[style]
    camera=shot(scene,(0,-.105*scale,.494*scale),(0,0,0),85)
    camera.data.dof.use_dof=True
    camera.data.dof.focus_distance=camera.location.length
    camera.data.dof.aperture_fstop=12
    write_frame(scene,out)


def walnut():
    mat,bs=material("Matte walnut desk",(.12,.057,.027),.53)
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    coord=nodes.new("ShaderNodeTexCoord").outputs["Object"]
    fiber=nodes.new("ShaderNodeVectorMath")
    fiber.operation="MULTIPLY"
    fiber.inputs[1].default_value=(4,165,95)
    link(coord,fiber.inputs[0])
    grain=nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value=5
    grain.inputs["Detail"].default_value=2.5
    link(fiber.outputs["Vector"],grain.inputs["Vector"])
    amp=nodes.new("ShaderNodeValToRGB")
    amp.color_ramp.elements[0].position=.18
    amp.color_ramp.elements[0].color=(.041,.020,.011,1)
    amp.color_ramp.elements[1].position=.82
    amp.color_ramp.elements[1].color=(.215,.110,.051,1)
    link(grain.outputs["Fac"],amp.inputs[0])
    link(amp.outputs[0],bs.inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.32
    bump.inputs["Distance"].default_value=.00015
    link(grain.outputs["Fac"],bump.inputs["Height"])
    link(bump.outputs["Normal"],bs.inputs["Normal"])
    slab("Walnut tabletop",(0,0,-.018),(2.00,1.25,.036),mat)


def tableau(cases, work):
    scene=configure(2200,1250,18418,False)
    scene.view_settings.view_transform="AgX"
    walnut()
    for i,(key,_,style,seed) in enumerate(cases):
        if style=="bookplate":
            x,y=(i-2.5)*.151,.151
        elif style=="postmark":
            x,y=(i-7.5)*.221,-.007
        else:
            x,y=(i-11.5)*.204,-.145
        angle=math.radians((-5,3,-3,5,0,-4,4)[i%7])
        place_piece(style,work/"masks"/(key+".png"),seed,(x,y,.00002),angle)
    window((0,0,0),.65,24,.30)
    shot(scene,(0,-.15,1.50),(0,0,0),85,1.07)
    write_frame(scene,work/"desk.png")


def detail(style,key,seed,work):
    scene=configure(1100,640,seed,False)
    scene.view_settings.view_transform="AgX"
    walnut()
    place_piece(style,work/"masks"/(key+".png"),seed,(0,0,.00002))
    window((0,0,0),.145,.8,.026)
    spec=ticket(seed) if style=="ticket" else None
    target={"bookplate":(.048,-.044,.0003),"postmark":(.064,-.018,.0003),
            "ticket":((spec["tear"]-spec["width"]/2)/1000,-.015,.0002) if spec else (0,0,0)}[style]
    camera=shot(scene,(target[0]+.070,target[1]-.105,.035),target,85,.028 if style!="postmark" else .050)
    camera.data.clip_start=.001
    write_frame(scene,work/f"detail-{style}.png")
