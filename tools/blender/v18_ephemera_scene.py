"""Physical cards, an envelope and admission tickets for Gate 18 R1."""
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

from v18_curated_review import aim, light, material, setup, slab, texture

ROOT=Path(__file__).resolve().parents[2]
MAPS=ROOT/"site/public/v18/curated/textures"


def paper(slot, maskfile, style):
    mat, bs = material(slot,(.75,.70,.61),.7)
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    uv=nodes.new("ShaderNodeTexCoord")
    mask=texture(mat,maskfile,True)
    mask.extension="CLIP"
    link(uv.outputs["UV"],mask.inputs["Vector"])
    raw=texture(mat,MAPS/f"{slot}-color-1024.webp")
    ink=nodes.new("ShaderNodeMixRGB")
    ink.inputs[2].default_value=(.056,.028,.018,1) if style!="postmark" else (.106,.038,.023,1)
    link(raw.outputs["Color"],ink.inputs[1])
    if style=="postmark":
        noise=nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value=230
        fade=nodes.new("ShaderNodeMapRange")
        fade.inputs["To Min"].default_value=.68
        fade.inputs["To Max"].default_value=1.0
        link(noise.outputs["Fac"],fade.inputs[0])
        darkness=nodes.new("ShaderNodeMath")
        darkness.operation="MULTIPLY"
        link(mask.outputs["Color"],darkness.inputs[0])
        link(fade.outputs[0],darkness.inputs[1])
        link(darkness.outputs[0],ink.inputs[0])
    else:
        link(mask.outputs["Color"],ink.inputs[0])
    link(ink.outputs[0],bs.inputs["Base Color"])
    rough=texture(mat,MAPS/f"{slot}-rough-1024.webp",True)
    limit=nodes.new("ShaderNodeMath")
    limit.operation="MAXIMUM"
    limit.inputs[1].default_value=.60
    link(rough.outputs["Color"],limit.inputs[0])
    link(limit.outputs[0],bs.inputs["Roughness"])
    normal=texture(mat,MAPS/f"{slot}-normal-1024.webp",True)
    norm=nodes.new("ShaderNodeNormalMap")
    norm.inputs["Strength"].default_value=.30
    link(normal.outputs["Color"],norm.inputs["Color"])
    link(norm.outputs["Normal"],bs.inputs["Normal"])
    return mat,mask.image


def mesh(name,verts,faces,width,height,mat):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    uv=data.uv_layers.new()
    for poly in data.polygons:
        for i in poly.loop_indices:
            x,y,z=verts[data.loops[i].vertex_index]
            uv.data[i].uv=(.5+x/width,.5+y/height)
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def board(width,height,depth,mat,ink_mask,style):
    w,h=width/2,height/2
    if style!="ticket":
        sx,sy=(210,273) if style=="bookplate" else (80,48)
        pixels=list(ink_mask.pixels) if style=="bookplate" else None
        iw,ih=ink_mask.size
        def height_at(x,y):
            if pixels is None:
                return depth
            k=4*(min(ih-1,round(y/ sy*(ih-1)))*iw+min(iw-1,round(x/sx*(iw-1))))
            return depth-.00008*pixels[k]
        points=[(width*x/sx-w,height*y/sy-h,height_at(x,y)) for y in range(sy+1) for x in range(sx+1)]
        faces=[(i,i+1,i+sx+2,i+sx+1) for y in range(sy) for x in range(sx) for i in (y*(sx+1)+x,)]
        obj=mesh("Letterpress grooves" if pixels else "Envelope",points,faces,width,height,mat)
    else:
        # A pair of vertices per row keeps the edge cutouts in the paper mesh.
        edge=[(w-.003,-h),(w,-h+.003)]
        radius=.0012
        for n in range(10):
            cy=-h+.005+n*.004
            for step in range(9):
                theta=math.pi*step/8
                edge.append((w-radius*math.sin(theta),cy-radius*math.cos(theta)))
        edge.extend([(w,h-.003),(w-.003,h)])
        points=[]
        for x,y in edge:
            left=-w+max(0,.003-(h-abs(y)))
            points.extend([(left,y,depth),(x,y,depth)])
        faces=[(i,i+1,i+3,i+2) for i in range(0,len(points)-2,2)]
        obj=mesh("Perforated ticket",points,faces,width,height,mat)
    solid=obj.modifiers.new("Measured cardstock thickness","SOLIDIFY")
    solid.thickness=depth
    return obj


def create(style, maskfile, out, seed):
    scene=setup(620,800) if style=="bookplate" else setup(800,500)
    bpy.context.preferences.filepaths.temporary_directory=os.environ["V18_BLENDER_TEMP"]
    scene.cycles.device="CPU"
    scene.cycles.seed=seed
    scene.cycles.samples=22
    scene.cycles.use_adaptive_sampling=False
    scene.render.dither_intensity=0
    scene.render.threads_mode="FIXED"
    scene.render.threads=4
    scene.cycles.denoiser="OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu=False
    scene.render.use_stamp=False
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.19
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode="RGBA"
    width,height,depth,slot={
        "bookplate":(.100,.130,.0004,"paper-cotton"),
        "postmark":(.160,.095,.00035,"paper-cotton"),
        "ticket":(.116,.048,.0003,"kraft"),
    }[style]
    mat,img=paper(slot,maskfile,style)
    board(width,height,depth,mat,img,style)
    if style=="postmark":
        edge,_=material("Envelope seam",(.66,.59,.50),.75)
        for side in (-1,1):
            seam=slab("Envelope fold",(side*.054,-.026,.00036),(.049,.0002,.00009),edge,0)
            seam.rotation_euler.z=side*.54
    light("5200 K raking key",(-.12,.086,.10),(0,0,0),2.8,.12)
    for obj in scene.objects:
        if obj.type=="LIGHT":
            obj.data.use_nodes=True
            nodes=obj.data.node_tree.nodes
            blackbody=nodes.new("ShaderNodeBlackbody")
            blackbody.inputs["Temperature"].default_value=5200
            emission=next(node for node in nodes if node.type=="EMISSION")
            obj.data.node_tree.links.new(blackbody.outputs[0],emission.inputs["Color"])
    bpy.ops.object.camera_add(location=(0,-.105,.494))
    camera=bpy.context.object
    camera.data.lens=85
    camera.data.sensor_width=36
    camera.data.dof.use_dof=True
    camera.data.dof.focus_distance=camera.location.length
    camera.data.dof.aperture_fstop=10
    scale=.83 if style=="bookplate" else .92 if style=="postmark" else .67
    camera.location*=scale
    camera.data.dof.focus_distance*=scale
    aim(camera,(0,0,0))
    scene.camera=camera
    out.parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath=str(out)
    bpy.ops.render.render(write_still=True)
