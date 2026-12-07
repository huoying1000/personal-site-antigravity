"""Render the Phase 19 temporary study with the live study's two cameras."""

import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_v17_desk_assets import CACHE, PUB, ROOT, cube, gl, lamp, mesh
from v17_pbr_materials import color, surface, wood
from v18_curated_review import surface as paper_surface, texture


PERIODS = {
    "late_night": (8000, None, 0.0, 0.60, 0.028),
    "predawn": (9000, 10, 5.0, 0.00, 0.052),
    "morning": (5600, 30, 22.0, 0.00, 0.31),
    "noon": (5800, 60, 25.0, 0.00, 0.35),
    "afternoon": (4800, 35, 19.0, 0.00, 0.29),
    "dusk": (3400, 15, 4.5, 0.56, 0.040),
    "night": (8000, None, 0.75, 1.00, 0.036),
}
DAY = {"morning", "noon", "afternoon"}
VIEWS = {"wide": (1440, 900), "narrow": (780, 1688)}
CURATED = PUB / "v18/curated"
VERSIONS = ROOT.parent / "v18-sources/study/V18_19.3b-r1"


def load_study(source):
    bpy.ops.wm.open_mainfile(filepath=str(source))
    book = bpy.data.objects["Book_Pivot"]
    lamp_root = bpy.data.objects["DeskLamp_V17"]
    selected = [book, *book.children_recursive, lamp_root, *lamp_root.children_recursive]
    book.parent = None
    selected.remove(bpy.data.objects["P110_Card_Hinge"])
    for obj in bpy.data.objects["P110_Card_Hinge"].children_recursive:
        selected.remove(obj)
    desk = [obj for obj in bpy.context.scene.objects
            if obj.name.startswith(("Walnut stave ", "Work surface", "Rounded front lipping"))]
    scene = bpy.context.scene
    selected.extend([*desk, scene.camera])
    for obj in list(scene.objects):
        if obj not in selected:
            bpy.data.objects.remove(obj, do_unlink=True)
    return scene, book, lamp_root, desk


def camera_for(scene, fit):
    views = json.loads((PUB / "v18/study/views.json").read_text(encoding="utf8"))["views"]
    view = views[fit]
    camera = scene.camera
    camera.location, target, up = [gl(view["camera"][key]) for key in ("position", "target", "up")]
    forward = (target - camera.location).normalized()
    right = forward.cross(up).normalized()
    up = right.cross(forward)
    camera.rotation_euler = Matrix((right, up, -forward)).transposed().to_euler()
    width, height = VIEWS[fit]
    camera.data.sensor_fit = "HORIZONTAL"
    camera.data.lens = camera.data.sensor_width / (2 * math.tan(math.radians(view["fov"]) / 2) * width / height)
    camera.data.clip_start = 0.025
    camera.data.dof.use_dof = True
    camera.data.dof.aperture_fstop = 20
    bpy.context.view_layer.update()
    return camera


def point(camera, fit, x, y, axis, value):
    width, height = VIEWS[fit]
    slope = camera.data.sensor_width / (2 * camera.data.lens)
    direction = camera.rotation_euler.to_matrix() @ Vector(
        ((2*x-1)*slope, (1-2*y)*slope*height/width, -1)
    )
    return camera.location + direction * ((value - camera.location[axis]) / direction[axis])


def uv_plane(name, material, width, height):
    obj = mesh(name, [(-width/2, -height/2, 0), (width/2, -height/2, 0),
                      (width/2, height/2, 0), (-width/2, height/2, 0)], [(0, 1, 2, 3)], material)
    uv = obj.data.uv_layers.new()
    for loop, coords in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = coords
    return obj


def print_material(name, path):
    material, shader = surface(name, "ddd1ba", .82)
    shader.inputs["Specular IOR Level"].default_value = .08
    image = texture(material, path)
    material.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    return material


def printed_stock(name, stock):
    material = paper_surface(stock, CURATED / "textures")
    tree = material.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Specular IOR Level"].default_value = .07
    shader.inputs["Roughness"].default_value = .91
    roughness = shader.inputs["Roughness"]
    tree.links.remove(roughness.links[0])
    mix = tree.nodes.new("ShaderNodeMixRGB")
    base = shader.inputs["Base Color"]
    tree.links.new(base.links[0].from_socket, mix.inputs[1])
    image = texture(material, CURATED / "ephemera" / f"{name}.webp")
    tree.links.new(image.outputs["Alpha"], mix.inputs[0])
    tree.links.new(image.outputs["Color"], mix.inputs[2])
    tree.links.new(mix.outputs["Color"], base)
    return material


def framed_print(identifier, location, width, ratio, timber):
    x, y, z = location
    height = width * ratio
    margin, rail = .009, .0048
    mat = surface("Cotton mat | natural", "dcd4bc", .88)[0]
    cube("Recessed mat", (x, y, z), (width+2*margin, .004, height+2*margin), mat, .0005)
    for sign in (-1, 1):
        cube("Walnut frame | side", (x+sign*(width/2+margin), y-.002, z),
             (rail, .009, height+2*margin+rail), timber, .0007)
        cube("Walnut frame | end", (x, y-.002, z+sign*(height/2+margin)),
             (width+2*margin-rail, .009, rail), timber, .0007)
    material = print_material(identifier, CURATED / "prints" / f"{identifier}-1200.webp")
    print_face = uv_plane(identifier, material, width, height)
    print_face.rotation_euler.x = math.pi/2
    print_face.location = (x, y-.0023, z)


def build_corner(scene, fit, book, lamp_root, desk):
    camera = camera_for(scene, fit)
    narrow = fit == "narrow"
    on_desk = lambda x, y: point(camera, fit, x, y, 2, 0)
    back = on_desk(.5, .705 if narrow else .62).y
    edge = on_desk(.5, .943).y
    depth = back - edge
    mid = (back + edge) / 2
    for obj in desk:
        obj.location.y = mid + obj.location.y * depth / .76
        obj.scale.y = depth / .76
    camera.data.dof.focus_distance = (on_desk(.5, .9) - camera.location).length

    wall, wall_bs = surface("Study | lime plaster", "ffffff", .89)
    nodes, links = wall.node_tree.nodes, wall.node_tree.links
    noise, bump = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeBump")
    noise.inputs["Scale"].default_value = 225
    bump.inputs["Strength"].default_value = .11
    bump.inputs["Distance"].default_value = .0005
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], wall_bs.inputs["Normal"])
    wall_y = back + .013
    cube("Plastered wall", (0, wall_y+.025, .28), (3, .05, 1.22), wall, .0008)
    cube("Plastered wall | below desk", (0, back+.01, -.18), (3, .016, .34), wall)
    on_wall = lambda x, y: point(camera, fit, x, y, 1, wall_y-.006)
    timber = wood()
    if narrow:
        placements = ((.55, .525, .047), (.837, .615, .032))
    else:
        placements = ((.597, .276, .122), (.790, .447, .069))
    for identifier, ratio, (x, y, width) in zip(
        ("print-rijks-rpp1953185", "print-rijks-rpp19133589"), (975/1200, 1200/848), placements
    ):
        framed_print(identifier, on_wall(x, y), width, ratio, timber)

    book.location = on_desk(.50, .816) if narrow else on_desk(.46, .80)
    book.scale = (.27,)*3 if narrow else (.42,)*3
    book.rotation_euler = (0, 0, math.radians(-9))
    cotton = paper_surface("paper-cotton", CURATED / "textures")
    for obj in book.children:
        if obj.name.startswith(("Left deckle gathering 24", "Right deckle gathering 24")):
            uv = obj.data.uv_layers.new()
            for loop in obj.data.loops:
                co = obj.data.vertices[loop.vertex_index].co
                uv.data[loop.index].uv = (abs(co.x)/.195, co.y/.255+.5)
            obj.data.materials[0] = cotton

    anchor = on_desk(.19 if narrow else .91, .758 if narrow else .69)
    scale = .36 if narrow else .49
    lamp_root.scale = (scale,)*3
    if not narrow:
        lamp_root.rotation_euler.z = math.pi
    pivot = lamp_root.rotation_euler.to_matrix()
    lamp_root.location = anchor - pivot @ Vector((-.435, .14, 0)) * scale
    bulb = lamp_root.location + pivot @ Vector((-.383, .108, .188)) * scale
    for material in {slot.material for obj in lamp_root.children for slot in obj.material_slots if slot.material}:
        alloy = material.node_tree.nodes.get("Principled BSDF")
        if alloy.inputs["Metallic"].default_value > .5:
            alloy.inputs["Roughness"].default_value = .59

    ephemera = (
        ("exlibris-02-800", "paper-cotton", .048, 800/620, -16, (.19, .882), (.67, .885)),
        ("stub-02-800", "kraft", .080, 500/800, 13, (.811, .74), (.78, .759)),
        ("postmark-03-800", "paper-cotton", .100, 500/800, -8, (.78, .914), (.87, .876)),
    )
    for identifier, stock, width, ratio, angle, portrait, landscape in ephemera:
        location = on_desk(*(portrait if narrow else landscape))
        if narrow:
            width *= .61
        artifact = uv_plane(identifier, printed_stock(identifier, stock), width, width*ratio)
        artifact.location = location+Vector((0, 0, .0012))
        artifact.rotation_euler.z = math.radians(angle)
        artifact.modifiers.new("Stock thickness", "SOLIDIFY").thickness = .001
        rounding = artifact.modifiers.new("Soft stock edges", "BEVEL")
        rounding.width, rounding.segments = .0002, 2
    linen = bpy.data.objects.new("Linen | tucked corner", bpy.data.meshes.new("Linen swatch"))
    scene.collection.objects.link(linen)
    linen.data.from_pydata([(-.061,-.047,0), (.051,-.047,.002), (.059,.044,0), (-.061,.039,.002)], [], [(0, 1, 2, 3)])
    uv = linen.data.uv_layers.new()
    for loop, coords in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = coords
    linen.data.materials.append(paper_surface("linen", CURATED / "textures"))
    linen.location = on_desk(.005 if narrow else .10, .919) + Vector((0, 0, .0015))
    linen.scale = (.55,)*3 if narrow else (.83,)*3
    linen.rotation_euler.z = math.radians(-18)
    linen.modifiers.new("Woven edge", "SOLIDIFY").thickness = .0012
    return wall_bs, bulb


def illuminate(scene, period, wall, bulb, palettes):
    for obj in list(scene.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)
    kelvin, angle, watts, lamp_strength, sky = PERIODS[period]
    wall_color = palettes["xiangse"]["dominant"] if period in DAY else palettes["qunqing"]["night"]["dominant"]
    wall.inputs["Base Color"].default_value = color(wall_color[1:])
    # Indirect sky on the plaster. Keep the warm practical on the desk and
    # the paper/print materials independent of this wall-only fill.
    wall.inputs["Emission Color"].default_value = color(wall_color[1:])
    wall.inputs["Emission Strength"].default_value = {
        "late_night": 1.35, "night": 2.15, "dusk": 2.65
    }.get(period, 0.0)
    world = scene.world
    world.use_nodes = True
    ambient = world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (.78, .85, 1, 1)
    ambient.inputs["Strength"].default_value = sky
    if watts:
        target = Vector((-.18, -.07, .065))
        elevation = math.radians(angle or 20)
        offset = Vector((-.80 * math.cos(elevation), -.60 * math.cos(elevation), math.sin(elevation))) * .65
        aperture = .42
        if period in DAY:
            azimuth, target_x, strength, aperture = {
                "morning": (20, -.26, .78, .15),
                "noon": (75, .05, 1.18, .24),
                "afternoon": (146, .20, 1.03, .13),
            }[period]
            azimuth = math.radians(azimuth)
            target.x = target_x
            offset = Vector((-math.cos(azimuth)*math.cos(elevation),
                             -math.sin(azimuth)*math.cos(elevation), math.sin(elevation))) * .80
            watts *= strength
        daylight = lamp("Window | broad key", "AREA", target+offset, target, watts, (1, 1, 1), aperture)
        if period in DAY:
            daylight.data.shape = "RECTANGLE"
            daylight.data.size_y = aperture * 2.4
            daylight.data.spread = math.radians(95)
        daylight.data.use_temperature, daylight.data.temperature = True, kelvin
    if lamp_strength:
        shade = lamp("Desk lamp | light under shade", "SPOT", bulb, bulb+Vector((-.09, -.12, -.20)),
                     .64*lamp_strength, (1, 1, 1), 112)
        shade.data.use_temperature, shade.data.temperature = True, 2700
        lamp("Desk lamp | warm bounce", "POINT", bulb+Vector((0, 0, -.018)), bulb,
             .08*lamp_strength, (1, .47, .18), 0).data.shadow_soft_size = .028


def load_palettes():
    path = ROOT / "site/src/theme/palettes.v1.json"
    return json.loads(path.read_text(encoding="utf8"))


def prepare_scene(source, target, fit):
    scene, book, lamp_root, desk = load_study(source)
    wall, bulb = build_corner(scene, fit, book, lamp_root, desk)
    graph = bpy.context.evaluated_depsgraph_get()
    # Evaluating the bevel stacks again in another Blender process can change
    # the tessellation. Keep their evaluated meshes, UVs and normals as input.
    baked = [
        (obj, bpy.data.meshes.new_from_object(obj.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph))
        for obj in scene.objects if obj.type == "MESH" and obj.modifiers
    ]
    for obj, data in baked:
        obj.modifiers.clear()
        obj.data = data
    scene["poster_camera_fit"] = fit
    scene["poster_lamp_origin"] = list(bulb)
    illuminate(scene, "afternoon", wall, bulb, load_palettes())
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target))


def remove_png_metadata(path):
    png = path.read_bytes()
    position = 8
    chunks = [png[:position]]
    while position < len(png):
        size, kind = struct.unpack_from(">I4s", png, position)
        end = position + size + 12
        # Preserve all pixel and color chunks, including the original IDAT.
        if kind not in {b"eXIf", b"tEXt", b"iTXt", b"zTXt", b"tIME"}:
            chunks.append(png[position:end])
        position = end
    path.write_bytes(b"".join(chunks))


def render_scene(source, output, fit, periods, samples, scale):
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    if scene.get("poster_camera_fit") != fit or any(obj.modifiers for obj in scene.objects if obj.type == "MESH"):
        raise ValueError(f"{source} is not a prepared {fit} study scene")
    wall = scene.objects["Plastered wall"].data.materials[0].node_tree.nodes["Principled BSDF"]
    bulb = Vector(scene["poster_lamp_origin"])
    palettes = load_palettes()
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.seed = 1932
    scene.cycles.use_animated_seed = False
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu = False
    scene.cycles.max_bounces = 6
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = -1.18
    scene.render.resolution_x, scene.render.resolution_y = VIEWS[fit]
    scene.render.resolution_percentage = scale
    scene.render.dither_intensity = 0
    scene.render.use_motion_blur = False
    scene.render.use_stamp = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"

    for period in periods:
        illuminate(scene, period, wall, bulb, palettes)
        stem = f"study-{period}-{VIEWS[fit][0]}w"
        path = output / f"{stem}.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        remove_png_metadata(path)
        print(f"{stem} SHA256 {hashlib.sha256(path.read_bytes()).hexdigest()}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true", help="Bake study meshes into independent Blender scene inputs")
    mode.add_argument("--out", type=Path, help="Write newly rendered PNG frames from the prepared scenes")
    parser.add_argument("--scene-dir", type=Path, default=VERSIONS)
    parser.add_argument("--source", type=Path, default=CACHE / "desk-hero-book.blend")
    parser.add_argument("--fit", nargs="+", choices=VIEWS, default=list(VIEWS))
    parser.add_argument("--period", nargs="+", choices=PERIODS, default=list(PERIODS))
    parser.add_argument("--samples", type=int, default=24)
    parser.add_argument("--scale", type=int, default=100)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    scenes = {fit: args.scene_dir.resolve() / f"study-{fit}.blend" for fit in args.fit}
    if args.prepare:
        if any(path.exists() for path in scenes.values()):
            raise FileExistsError("Choose a new directory for changed study geometry")
        args.scene_dir.mkdir(parents=True, exist_ok=True)
        for fit, path in scenes.items():
            prepare_scene(args.source.resolve(), path, fit)
        return
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for fit, path in scenes.items():
        render_scene(path, output, fit, args.period, args.samples, args.scale)


if __name__ == "__main__":
    main()
