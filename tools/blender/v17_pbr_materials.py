"""Offline metre-scale shaders. Static procedural shading is delivered in Cycles plates."""
import bpy

def linear(s):
    v = int(s, 16) / 255
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4

def color(hexcode):
    return tuple(linear(hexcode[i:i + 2]) for i in (0, 2, 4)) + (1,)

def surface(name, hue, rough=.55, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = color(hue)
    bs = m.node_tree.nodes.get("Principled BSDF")
    for key, val in [("Base Color", color(hue)), ("Roughness", rough), ("Metallic", metal)]:
        bs.inputs[key].default_value = val
    return m, bs

def wood():
    mat, bs = surface("Black walnut | waxed quarter cut", "493020", .46)
    tree = mat.node_tree
    n, wire = tree.nodes.new, tree.links.new
    xyz = n("ShaderNodeTexCoord")
    stretch = n("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (13, 170, 105)
    wire(xyz.outputs["Object"], stretch.inputs[0])
    grain = n("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 1.9
    grain.inputs["Distortion"].default_value = .65
    wire(stretch.outputs[0], grain.inputs["Vector"])
    stripe = n("ShaderNodeTexWave")
    stripe.bands_direction = 'Y'
    stripe.inputs["Scale"].default_value = .32
    stripe.inputs["Distortion"].default_value = 4.8
    wire(stretch.outputs[0], stripe.inputs["Vector"])
    merge = n("ShaderNodeMixRGB")
    merge.inputs[0].default_value = .17
    wire(grain.outputs["Fac"], merge.inputs[1])
    wire(stripe.outputs["Fac"], merge.inputs[2])
    ramp = n("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .23
    ramp.color_ramp.elements[0].color = color("3a261a")
    ramp.color_ramp.elements[1].position = .76
    ramp.color_ramp.elements[1].color = color("63462e")
    ramp.color_ramp.elements.new(.52).color = color("543928")
    wire(merge.outputs[0], ramp.inputs[0])
    wire(ramp.outputs[0], bs.inputs["Base Color"])
    pore = n("ShaderNodeTexVoronoi")
    pore.inputs["Scale"].default_value = 9
    wire(stretch.outputs[0], pore.inputs[0])
    bump = n("ShaderNodeBump")
    bump.inputs["Distance"].default_value = .00008
    bump.inputs["Strength"].default_value = .14
    wire(pore.outputs["Distance"], bump.inputs["Height"])
    wire(bump.outputs[0], bs.inputs["Normal"])
    rough = n("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = .36
    rough.inputs["To Max"].default_value = .58
    wire(grain.outputs[0], rough.inputs[0])
    wire(rough.outputs[0], bs.inputs["Roughness"])
    bs.inputs["Coat Weight"].default_value = .12
    return mat

def textile(name, hue, shade=False):
    mat, bs = surface(name, hue, .77)
    tree = mat.node_tree
    coord = tree.nodes.new("ShaderNodeTexCoord")
    waves = []
    for axis in ('X', 'Y'):
        wave = tree.nodes.new("ShaderNodeTexWave")
        wave.bands_direction = axis
        wave.inputs["Scale"].default_value = 1470 if axis == 'X' else 1150
        wave.inputs["Distortion"].default_value = .65
        tree.links.new(coord.outputs['Object'], wave.inputs["Vector"])
        waves.append(wave)
    mix = tree.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY"
    for i, wave in enumerate(waves):
        tree.links.new(wave.outputs["Fac"], mix.inputs[i])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = .00012
    bump.inputs["Strength"].default_value = .16
    tree.links.new(mix.outputs[0], bump.inputs['Height'])
    tree.links.new(bump.outputs[0], bs.inputs['Normal'])
    bs.inputs['Sheen Weight'].default_value = .24
    if shade:
        bs.inputs["Subsurface Weight"].default_value = .13
        bs.inputs["Subsurface Scale"].default_value = .0015
    return mat
