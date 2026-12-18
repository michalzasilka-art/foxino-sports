"""Review-render look for the cartoon-with-outline art direction (only for previews; the GLB is not changed).

apply(scene) turns every material into a two-step cel shade (texture colour lit, x SHADOW in shadow, unlit emission
so the painted colours show as they are) and adds a compositor outline pass: Sobel edges on log depth (silhouettes,
alpha-cut leaf edges, overlaps) and on the normal pass (creases), thickened by one pixel and drawn in OUTLINE.
This stands in for C3's in-game screen edge pass, so the sheets show how the kit reads under it.
"""
import bpy

SHADOW, OUTLINE = 0.66, (0.012, 0.010, 0.017, 1.0)          # outline #1d1a24 (plan: ART DIRECTION CHANGE), linear


def _toon_material(m):
    nt = m.node_tree
    if nt is None:
        return
    N, L = nt.nodes, nt.links
    bsdf = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    out = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
    if bsdf is None or out is None:
        return
    bc = bsdf.inputs['Base Color']
    if bc.is_linked:
        col = bc.links[0].from_socket
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = bc.default_value; col = rgb.outputs[0]
    al = bsdf.inputs['Alpha']; alpha = al.links[0].from_socket if al.is_linked else None
    diff = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); L.new(diff.outputs[0], s2r.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].color = (SHADOW, SHADOW, SHADOW, 1); cr.elements[1].position = 0.42; cr.elements[1].color = (1, 1, 1, 1)
    L.new(s2r.outputs['Color'], ramp.inputs['Factor'])
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    L.new(col, mul.inputs[6]); L.new(ramp.outputs['Color'], mul.inputs[7])
    em = N.new('ShaderNodeEmission'); L.new(mul.outputs[2], em.inputs['Color'])
    if alpha is not None:
        tr = N.new('ShaderNodeBsdfTransparent'); mix = N.new('ShaderNodeMixShader')
        L.new(alpha, mix.inputs['Fac']); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], out.inputs['Surface'])
    else:
        L.new(em.outputs[0], out.inputs['Surface'])


def _outline(sc, width=1):
    vl = sc.view_layers[0]; vl.use_pass_z = True; vl.use_pass_normal = True
    ng = bpy.data.node_groups.new('ToonOutline', 'CompositorNodeTree'); sc.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = ng.nodes, ng.links
    rl = N.new('CompositorNodeRLayers'); out = N.new('NodeGroupOutput')
    def math(op, a, b=None, v=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        L.new(a, n.inputs[0])
        if b is not None:
            L.new(b, n.inputs[1])
        elif v is not None:
            n.inputs[1].default_value = v
        return n.outputs[0]
    def sobel(sock):
        f = N.new('CompositorNodeFilter'); f.inputs['Type'].default_value = 'Sobel'; L.new(sock, f.inputs['Image']); return f.outputs[0]
    ld = math('LOGARITHM', math('ADD', rl.outputs['Depth'], v=0.0), v=2.718281828)
    e_d = math('GREATER_THAN', sobel(ld), v=0.10)
    e_n = math('GREATER_THAN', sobel(rl.outputs['Normal']), v=1.6)
    edge = math('MAXIMUM', e_d, e_n)
    if width:
        try:
            de = N.new('CompositorNodeDilateErode')
            L.new(edge, de.inputs[0])
            for k in ('Size', 'Distance'):
                if k in de.inputs:
                    de.inputs[k].default_value = width
            edge = de.outputs[0]
        except Exception as e:                                                 # thinner lines still read
            print('TOON no dilate', e)
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    L.new(edge, mix.inputs['Factor']); L.new(rl.outputs['Image'], mix.inputs[6]); mix.inputs[7].default_value = OUTLINE
    L.new(mix.outputs[2], out.inputs[0])


def apply(sc, outline=True):
    for m in bpy.data.materials:
        _toon_material(m)
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    if outline:
        _outline(sc)
    print('TOON look on')
