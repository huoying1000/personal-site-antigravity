"""Render V18 museum-wall and 15° / 45° material-study evidence in Blender."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
MATERIALS = ("paper-cotton", "paper-laid", "linen", "kraft")


def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def material(name, color, roughness=.7):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=roughness
    return mat,bs


def texture(mat,path,noncolor=False):
    node=mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image=bpy.data.images.load(str(path),check_existing=True)
    if noncolor:
        node.image.colorspace_settings.name="Non-Color"
    return node


def slab(name,loc,scale,mat,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    obj=bpy.context.object
    obj.name=name
    obj.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod=obj.modifiers.new("Edge bevel","BEVEL")
        mod.width=bevel
        mod.segments=3
        normals=obj.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        normals.keep_sharp=True
    return obj


def plane(name,loc,width,height,mat):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc)
    obj=bpy.context.object
    obj.name=name
    obj.scale=(width,height,1)
    obj.data.materials.append(mat)
    return obj


def light(name,loc,target,energy,size):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=energy
    data.shape="DISK"
    data.size=size
    data.color=(1,.91,.78)
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location=loc
    aim(obj,target)


def setup(width,height):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.samples=20
    scene.cycles.use_denoising=True
    scene.cycles.seed=1804
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.view_settings.view_transform="AgX"
    scene.world=bpy.data.worlds.new("Gallery ambient")
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value=(.44,.52,.62,1)
    bg.inputs[1].default_value=.28
    return scene


def camera(scene,loc,target,scale):
    bpy.ops.object.camera_add(location=loc)
    scene.camera=bpy.context.object
    scene.camera.data.type="ORTHO"
    scene.camera.data.ortho_scale=scale
    aim(scene.camera,target)


def render(scene,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)


def surface(slot,tiles):
    mat,bs=material(slot,(.8,.72,.60))
    links=mat.node_tree.links
    for role,socket in (("color","Base Color"),("rough","Roughness")):
        node=texture(mat,tiles/f"{slot}-{role}-1024.webp",role=="rough")
        links.new(node.outputs["Color"],bs.inputs[socket])
    node=texture(mat,tiles/f"{slot}-normal-1024.webp",True)
    nm=mat.node_tree.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value=.80
    links.new(node.outputs["Color"],nm.inputs["Color"])
    links.new(nm.outputs["Normal"],bs.inputs["Normal"])
    if slot=="paper-laid":
        coord=mat.node_tree.nodes.new("ShaderNodeTexCoord")
        scale=mat.node_tree.nodes.new("ShaderNodeVectorMath")
        scale.operation="MULTIPLY"
        scale.inputs[1].default_value=(2.10,1.48,1)
        links.new(coord.outputs["UV"],scale.inputs[0])
        for node in mat.node_tree.nodes:
            if node.type=="TEX_IMAGE":
                links.new(scale.outputs["Vector"],node.inputs["Vector"])
    return mat


def material_study(slot,angle,tiles,out):
    scene=setup(650,460)
    desk,unused=material("Smoked oak",(.105,.066,.039),.48)
    thickness=.0012 if slot=="linen" else .0005
    slab("Desk",(0,0,-.012),(.92,.75,.024),desk,.004)
    slab("Sheet edge",(0,0,thickness/2),(.210,.148,thickness),surface(slot,tiles),.00012)
    plane("A5 map",(0,0,thickness+.00006),.210,.148,surface(slot,tiles))
    theta=math.radians(angle)
    light("Window rake",(-.086,-.266,.28*math.tan(theta)),(0,0,0),2.4,.045)
    camera(scene,(.085,-.19,.19),(0,0,0),.31)
    render(scene,out/f"{slot}-{angle:02}.png")


def wall(rows,tiles,out):
    scene=setup(1850,1160)
    plaster,_=material("Warm white plaster",(.80,.765,.708),.79)
    wood,wood_bs=material("Walnut frames",(.102,.054,.032),.43)
    noise=wood.node_tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=9
    ramp=wood.node_tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(.052,.027,.015,1)
    ramp.color_ramp.elements[1].color=(.155,.082,.043,1)
    wood.node_tree.links.new(noise.outputs["Fac"],ramp.inputs[0])
    wood.node_tree.links.new(ramp.outputs["Color"],wood_bs.inputs["Base Color"])
    matboard,_=material("Warm paper mount",(.825,.77,.66),.91)
    slab("Plaster wall",(0,0,-.062),(5,3.4,.12),plaster)
    # The museum images remain whole; the frame and mount adapt to each aspect.
    for n,row in enumerate(rows):
        img=tiles/f"{row['id']}-1200.webp"
        art,bs=material(row["id"],(.8,.78,.72),.84)
        node=texture(art,img)
        art.node_tree.links.new(node.outputs["Color"],bs.inputs["Base Color"])
        art.node_tree.links.new(node.outputs["Color"],bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value=.15
        ar=node.image.size[0]/node.image.size[1]
        w,h=(min(.72,.62*ar),min(.62,.72/ar))
        x=(n%4-1.5)*.94
        y=(.5-n//4)*.87
        border=.046
        rail=.025
        slab("Mount",(x,y,.026),(w+2*border,h+2*border,.044),matboard,.004)
        plane("Uncropped print",(x,y,.050),w,h,art)
        for sign in (-1,1):
            slab("Frame horizontal",(x,y+sign*(h/2+border),.054),
                 (w+2*border+rail,rail,.045),wood,.003)
            slab("Frame vertical",(x+sign*(w/2+border),y,.054),
                 (rail,h+2*border-rail,.045),wood,.003)
    light("Afternoon side window",(-2.0,1.5,2.2),(.1,0,0),410,1.35)
    camera(scene,(0,0,5),(0,0,.01),4.30)
    scene.camera.rotation_euler=(0,0,0)
    render(scene,out/"wall.png")


if __name__ == "__main__":
    source,out,kind=sys.argv[sys.argv.index("--")+1:]
    source,out=Path(source),Path(out)
    if kind=="wall":
        data=json.loads((ROOT/"tools/curate/registry.json").read_bytes())
        selected=data["wallSelection"]
        wall([r for r in data["prints"] if r["id"] in selected],source,out)
    else:
        for slot in MATERIALS:
            for theta in (15,45):
                material_study(slot,theta,source,out)
