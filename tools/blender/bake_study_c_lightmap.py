"""20.1b · Blender 4.x / Cycles single-map bake for the study (UV2 atlas exported from the runtime by `v18_study_c_bake.py --export-atlas`).
Same channel contract as the Chromium baker: R = sun visibility behind the objects for one direction (window opening is NOT an occluder:
Room_* walls/floor/outside and the lamp shade/bulb/bookcase receive but do not occlude the sun), B = ambient occlusion limited to --aomax metres.
Writes <out>/blender-R.npy, blender-B.npy, blender-cov.npy (float32, SxS, row 0 = v 0) and blender-bake.json (version, device, samples, seconds).
Run:  blender.exe -b --factory-startup -P tools/blender/bake_study_c_lightmap.py -- ATLAS.json OUT_DIR sx sy sz [aomax=0.7] [samples=128] [device=CPU|GPU]
No add-ons, no new dependencies (numpy ships with Blender)."""
import base64, json, math, sys, time
from pathlib import Path
import bpy
import numpy as np

atlas_path, out = Path(sys.argv[sys.argv.index('--') + 1]), Path(sys.argv[sys.argv.index('--') + 2])
rest = sys.argv[sys.argv.index('--') + 3:]
sun = [float(v) for v in rest[:3]]; aomax = float(rest[3]) if len(rest) > 3 else .7
samples = int(rest[4]) if len(rest) > 4 else 128; device = rest[5] if len(rest) > 5 else 'CPU'
out.mkdir(parents=True, exist_ok=True)
data = json.loads(atlas_path.read_text(encoding='utf8')); S = data['size']
f32 = lambda s: np.frombuffer(base64.b64decode(s), np.float32)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'; c = scene.cycles
c.samples = samples; c.use_denoising = False; c.device = 'GPU' if device == 'GPU' else 'CPU'
if c.device == 'GPU':
    prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'OPTIX'; prefs.refresh_devices()
    for d in prefs.devices: d.use = d.type == 'OPTIX'
scene.view_settings.view_transform = 'Standard'

img = bpy.data.images.new('bake', S, S, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
mat = bpy.data.materials.new('bake'); mat.use_nodes = True
nt = mat.node_tree; node = nt.nodes.new('ShaderNodeTexImage'); node.image = img; nt.nodes.active = node
nt.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.8, .8, .8, 1)
objs = []
for m in data['meshes']:
    n = m['count']; pos, nrm, uv = f32(m['pos']), f32(m['nrm']), f32(m['uv1'])
    me = bpy.data.meshes.new(m['name'])
    me.vertices.add(n); me.vertices.foreach_set('co', pos)
    me.loops.add(n); me.loops.foreach_set('vertex_index', np.arange(n, dtype=np.int32))
    me.polygons.add(n // 3); me.polygons.foreach_set('loop_start', np.arange(0, n, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(n // 3, 3, np.int32)) if hasattr(me.polygons[0], 'loop_total') else None
    me.update(calc_edges=True)
    me.uv_layers.new(name='UV1').data.foreach_set('uv', uv)
    me.normals_split_custom_set_from_vertices(nrm.reshape(-1, 3).tolist()) if hasattr(me, 'normals_split_custom_set_from_vertices') else None
    me.materials.append(mat)
    o = bpy.data.objects.new(m['name'], me); scene.collection.objects.link(o); o['sunOcc'] = m['sunOcc']; o['aoOcc'] = m['aoOcc']; objs.append(o)
bpy.context.view_layer.update()

def select_all():
    for o in bpy.data.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

def clear(): img.pixels.foreach_set(np.zeros(S * S * 4, np.float32)); img.update()
def read(): a = np.empty(S * S * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(S, S, 4)
def occluders(key):
    for o in objs:
        on = bool(o[key]); o.visible_shadow = on; o.visible_diffuse = on; o.visible_glossy = False; o.visible_transmission = False; o.visible_camera = True
def bake(kind, **kw):
    clear(); select_all(); t = time.monotonic()
    bpy.ops.object.bake(type=kind, margin=0, use_clear=False, **kw)
    return read(), time.monotonic() - t

info = {'blender': bpy.app.version_string, 'device': c.device, 'samples': samples, 'sun': sun, 'aomax': aomax, 'size': S}
# R: a white sun lamp (angle 0 → hard shadow like the runtime's), world dark, only sunOcc objects cast.
# A direct-only DIFFUSE bake of a white surface is cos(N,L) * visibility; the NORMAL bake (OBJECT space = world, identity transforms) gives cos,
# so visibility = value / cos on front-facing texels (cos > 0.05). Back-facing texels cannot be told apart and get 1 (the runtime multiplies by N.L = 0 there).
import mathutils
world = bpy.data.worlds.new('w'); world.use_nodes = True; scene.world = world
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
bsdf = nt.nodes['Principled BSDF']; nt.nodes.remove(bsdf)
dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (1, 1, 1, 1); nt.links.new(dif.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
nt.nodes.active = node
lamp = bpy.data.lights.new('sun', 'SUN'); lamp.energy = math.pi; lamp.angle = 0
lo = bpy.data.objects.new('sun', lamp); scene.collection.objects.link(lo)
d = np.array(sun) / np.linalg.norm(sun)
lo.rotation_euler = mathutils.Vector(d.tolist()).to_track_quat('Z', 'Y').to_euler()  # lamp -Z points along -d, i.e. toward the surface
occluders('sunOcc')
diff, t1 = bake('DIFFUSE', pass_filter={'DIRECT'})
nrm, _ = bake('NORMAL', normal_space='OBJECT')
n = nrm[..., :3] * 2 - 1; cos = n @ d.astype(np.float32)
front = cos > .05
R = np.ones((S, S), np.float32); R[front] = np.clip(diff[..., 0][front] / cos[front], 0, 1.2)
info['shadowSeconds'] = round(t1, 2); info['diffuseScale'] = float(np.median(R[front & (diff[..., 0] > 0)])); info['frontFacingTexels'] = int(front.sum())
np.save(out / 'blender-cos.npy', cos.astype(np.float32))
# B: ambient occlusion limited to aomax (world light distance), only aoOcc objects occlude.
bpy.data.lights.remove(lamp)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1
world.light_settings.ao_factor = 1.0; world.light_settings.distance = aomax
occluders('aoOcc')
ao, t2 = bake('AO'); B = ao[..., 0].copy(); info['aoSeconds'] = round(t2, 2)
# coverage: the same charts, flat white emission (alpha-free mask of baked texels).
for o in objs: o.visible_shadow = o.visible_diffuse = True
em = nt.nodes.new('ShaderNodeEmission'); outn = nt.nodes['Material Output']
nt.links.new(em.outputs[0], outn.inputs['Surface']); nt.nodes.active = node
cov, _ = bake('EMIT'); cov = (cov[..., 0] > .5).astype(np.float32)
np.save(out / 'blender-R.npy', R); np.save(out / 'blender-B.npy', B); np.save(out / 'blender-cov.npy', cov)
info['coverageTexels'] = int(cov.sum())
(out / 'blender-bake.json').write_text(json.dumps(info, indent=1), encoding='utf8')
print('BAKE_DONE', json.dumps(info))
