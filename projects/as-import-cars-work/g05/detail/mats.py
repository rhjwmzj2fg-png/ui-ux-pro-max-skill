# Материалы: только то, что понимает glTF (картинки + числа), поэтому в браузере будет то же самое.
import bpy, numpy as np, os
TEX = os.environ.get('X5TEX', 'tex')
def srgb(h):
    if not isinstance(h, str): return tuple(h)+((1,) if len(h) == 3 else ())
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def img(f, data):
    p = os.path.join(TEX, f); i = bpy.data.images.get(f) or bpy.data.images.load(p); i.name = f; i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
def make(name, col='#808080', rough=.5, metal=0., tex=None, tile=.06, nor=1., coat=0., coat_rough=.03, trans=0., ior=1.5, emit=None, power=0., sheen=0., alpha=1., ctex=False, rot=0., spec=.5, colmap=None, ormap=True, uv='UVMap', emap=None, amap=None, blend=None, coat_nor=None, aniso=0., stint=None):
    """tex: имя набора (_n, _orm, _c); tile: сторона плитки в метрах; colmap/emap: готовые картинки на развёртке 0..1"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; I = b.inputs; c = srgb(col); I['Base Color'].default_value = c; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior; I['Specular IOR Level'].default_value = spec
    I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = coat_rough; I['Transmission Weight'].default_value = trans; I['Sheen Weight'].default_value = sheen; I['Alpha'].default_value = alpha; I['Anisotropic'].default_value = aniso
    if sheen: I['Sheen Roughness'].default_value = .4
    if stint: I['Specular Tint'].default_value = srgb(stint)
    if emit is not None: I['Emission Color'].default_value = srgb(emit); I['Emission Strength'].default_value = power
    L = t.links.new
    def node(f, data, scale):
        n = t.nodes.new('ShaderNodeTexImage'); n.image = img(f, data); u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = uv
        if scale: p = t.nodes.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = (scale if isinstance(scale, tuple) else (scale, scale))+(1,); p.inputs['Rotation'].default_value = (0, 0, rot); L(u.outputs[0], p.inputs[0]); L(p.outputs[0], n.inputs[0])
        else: L(u.outputs[0], n.inputs[0])
        return n
    if tex:
        s = (1/tile[0], 1/tile[1]) if isinstance(tile, tuple) else 1/tile; n = node(tex+'_n.png', True, s); q = t.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nor; L(n.outputs[0], q.inputs['Color']); L(q.outputs[0], I['Normal'])
        if ormap: n = node(tex+'_orm.png', True, s); q = t.nodes.new('ShaderNodeSeparateColor'); L(n.outputs[0], q.inputs[0]); L(q.outputs[1], I['Roughness']); L(q.outputs[2], I['Metallic'])
        if ctex:
            n = node(tex+'_c.png', False, s); q = t.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs['Factor'].default_value = 1; q.inputs[7].default_value = c; L(n.outputs[0], q.inputs[6]); L(q.outputs[2], I['Base Color'])
    if colmap: n = node(colmap, False, None); L(n.outputs[0], I['Base Color']); 
    if amap: n = node(amap, False, None) if amap != colmap else n; L(n.outputs[1], I['Alpha'])
    if emap: n = node(emap, False, None); L(n.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = power
    if blend: m.surface_render_method = 'BLENDED' if blend == 'BLEND' else 'DITHERED'
    m.diffuse_color = c; return m

# палитра салона: цвет кожи и вставки меняет конфигуратор
def cabin(leather='#4a2b20', stitch='#d3a873', decor='tetragon', dash='#141417', roof='#1b1b1d'):
    M = {}; a = lambda k, *p, **q: M.__setitem__(k, make('X5_'+k, *p, **q))
    a('leather', leather, tex='merino', tile=.048, nor=.9); a('leather_vernasca', leather, tex='leather', tile=.064, nor=1.); a('leather_perf', leather, tex='perf', tile=.0512, nor=1., ctex=True)
    a('leather_smooth', leather, tex='merino', tile=.048, nor=.55); a('leather_rim', '#131315', tex='nappa', tile=.05, nor=.55, rough=.42); a('dash_top', dash, tex='nappa', tile=.07, nor=.75); a('dash_low', '#0f0f11' if dash == '#141417' else dash, tex='nappa', tile=.07, nor=.75); a('plastic', '#141416', rough=.55, tex='grain', tile=.05, nor=.35); a('plastic_smooth', '#101012', rough=.42); a('door_reflex', '#b80d15', tex='reflex', tile=(.0052, .0045), nor=.6, rough=.22, spec=.35, ctex=True, ormap=False, stint='#ff140c')
    a('cover', '#1a1b1d', rough=.62, tex='grain', tile=.028, nor=.22); a('mirror_back', '#3c3e41', rough=.42, metal=.25); a('mirror', '#c3c8cc', rough=.015, metal=1.); a('piano', '#050506', rough=.045, coat=1., coat_rough=.02, spec=.6); a('button', '#0b0b0d', rough=.34, spec=.45); a('alu', '#c9c8c4', rough=.27, metal=1.); a('alu_dark', '#6e6e70', rough=.33, metal=1.); a('chrome', '#e9eaec', rough=.06, metal=1.)
    if decor == 'tetragon': a('decor', '#ffffff', tex='tetragon', tile=(.0315, .03036), ctex=True, nor=1., coat=.3, coat_rough=.1)
    else: a('decor', '#ffffff', tex=decor, tile=.24, ctex=True, nor=.8, coat=.25, coat_rough=.25)
    a('stitch', stitch, rough=.62, sheen=.3); a('stitch_dark', '#5d5b58', rough=.65); a('stitch_dash', '#8d8e91', rough=.6); a('stitch_rim', '#3a3b3e', rough=.6); a('speaker', '#373a3f', rough=.36, metal=.6); a('satin_graphite', '#8b8f97', rough=.4, metal=.7); a('satin_dark', '#3a3b3d', rough=.36, spec=.5); a('roof', roof, tex='knit', tile=.025, ctex=True, nor=.8, sheen=.15); a('carpet', '#28282b', tex='carpet', tile=.08, ctex=True, nor=.7, sheen=.3); a('belt', '#0c0c0d', tex='belt', tile=.012)
    a('rib', '#111114', tex='rib', tile=(.0292, .02944), nor=1.); a('seal_soft', '#131315', tex='knit', tile=.022, nor=.55, rough=.92, sheen=.25); a('rubber', '#0c0c0d', rough=.72); a('black', '#020202', rough=.8); a('glass_black', '#030304', rough=.03, coat=1., coat_rough=.01, spec=.6); a('crystal', '#ffffff', rough=.0, trans=1., ior=1.52); a('steel', '#b9b9b6', rough=.3, metal=1., tex='brushed', tile=.05, ormap=False)
    h = lambda c: np.array([int(c[i:i+2], 16) for i in (1, 3, 5)]); mix = lambda c, d, k: '#%02x%02x%02x' % tuple(int(round(v)) for v in h(c)*(1-k)+h(d)*k)
    a('lining', mix(leather, '#cbbdb6', .26), tex='knit', tile=.018, nor=.7, rough=.8, sheen=.2); a('print', '#d6d6d2', rough=.55); a('print_dim', '#85888a', rough=.6)
    a('lamp', '#ffffff', rough=.16, coat=1., colmap='lamp_c.png', emap='lamp_e.png', power=1.15); a('lamp_rim', '#8d7a58', rough=.16, coat=1., emit='#eec053', power=.60); a('lamp_gold', '#6b4a1c', rough=.18, metal=.9, tex='rib', tile=.0022, nor=1.2, emit='#b86f1e', power=.13); a('grip', '#313233', rough=.40); a('label', '#ffffff', rough=.55, colmap='label_c.png'); a('lamp_lens', '#77746e', rough=.32, spec=.5, emit='#e9c88e', power=.10); a('lamp_hot', '#ffffff', rough=.3, emit='#ffe6bd', power=6.)
    a('ambient', '#1018b0', rough=.4, emit='#0b18ff', power=1.25); a('ambient_wash', '#1018b0', rough=.4, emit='#0b18ff', power=14.); a('ambient_core', '#5a68ff', rough=.4, emit='#4a5cff', power=3.2); a('red', '#b01212', rough=.3, coat=.6)
    a('icons_white', '#f2f2f0', rough=.4, emit='#ffffff', power=.35); a('gold', '#e2c48c', rough=.25, metal=1.); a('leather_shift', '#2c2d30', rough=.6, tex='grain', tile=.03, nor=.8)
    for k, p in (('cluster', 1.5), ('center', 1.5), ('climate', 1.2), ('rear', 1.2)): a('scr_'+k, '#010102', rough=.16, spec=.5, coat=1., coat_rough=.02, emap='scr_%s.png' % k, power=p)
    a('hud_tray', '#060607', rough=.68, tex='grain', tile=.05, nor=.3)
    a('scr_hud', '#000000', rough=1., spec=0., emap='scr_hud.png', amap='scr_hud.png', power=2.4, blend='BLEND')     # проекция: свет поверх улицы, фон прозрачный
    a('roundel_blue', '#0352a8', rough=.16, coat=.25); a('roundel_white', '#e8eaec', rough=.16, metal=.35, coat=1.); a('roundel_black', '#050506', rough=.08, coat=1.); a('satin_silver', '#a4a6a8', rough=.36, metal=.9)
    a('spk_open', '#1b1c1f', tex='hole', tile=.0136, ctex=True); a('spk_dim', '#1b1c1f', tex='dimple', tile=.0136, ctex=True)
    a('mat', '#222225', tex='mat', tile=.072, ctex=True, nor=.7, sheen=.35); a('mat_edge', '#0d0d0f', tex='nappa', tile=.03, nor=.5, rough=.7)
    a('toggle', '#3c3c42', rough=.3, metal=1.)
    a('speaker_bw', '#313235', rough=.41, metal=.45); a('logo_dim', '#6e6e74', rough=.42, metal=.2); a('logo_light', '#d9d9d6', rough=.34, metal=.55); a('steel_perf', '#c2c1bd', tex='sheet', tile=(.0144, .012471), ctex=True, nor=1.); a('steel_bw', '#b2b2b4', rough=.33, metal=1., tex='brushed', tile=.05, nor=.45, ormap=False)
    a('icons_dark', '#050505', rough=.45, amap='icons.png', blend='BLEND')
    a('icons', '#ffffff', rough=.5, colmap='icons.png', amap='icons.png', emap='icons.png', power=.12, blend='BLEND'); return M
def thin(name, tint='#ffffff', rough=0., ior=1.5):
    """тонкое стекло: пропускает свет без преломления и отражает по Френелю (в браузере тот же вид даёт MeshPhysicalMaterial)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; a, g, x, f, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfAnisotropic'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'), N('ShaderNodeOutputMaterial'); a.inputs[0].default_value = srgb(tint); g.inputs['Color'].default_value = (1, 1, 1, 1); g.inputs['Roughness'].default_value = rough; f.inputs['IOR'].default_value = ior
    n = N('ShaderNodeNewGeometry'); q = N('ShaderNodeMapRange'); q.inputs[3].default_value = ior; q.inputs[4].default_value = 1/ior; t.links.new(n.outputs['Backfacing'], q.inputs[0]); t.links.new(q.outputs[0], f.inputs['IOR']); t.links.new(f.outputs[0], x.inputs[0]); t.links.new(a.outputs[0], x.inputs[1]); t.links.new(g.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0]); m.diffuse_color = srgb(tint)[:3]+(.3,); return m
def body(paint='#dfe1e2', metal=.0, rough=.32, drl=0., beam=0.):
    drl, beam = drl or float(os.environ.get('DRL', 0)), beam or float(os.environ.get('BEAM', 0))
    M = {}; a = lambda k, *p, **q: M.__setitem__(k, make('X5_'+k, *p, **q))
    a('paint', paint, rough=rough, metal=metal, coat=1., coat_rough=.02); a('paint_in', paint, rough=.45, coat=.4, coat_rough=.2); a('plastic_ext', '#1c1d1f', rough=.55, tex='grain', tile=.032, nor=.30); a('gloss', '#050506', rough=.06, coat=1., coat_rough=.02); a('tyre', '#0c0c0d', rough=.62); a('rim', '#a9acb0', rough=.28, metal=1.); a('rim_face', '#c4c1bb', rough=.2, metal=1., tex='lathe', tile=.012, nor=.5, coat=.6, coat_rough=.03); a('rim_paint', '#7f8081', rough=.34, metal=.8, coat=.7, coat_rough=.05); a('rim_orbit', '#6a6d6c', rough=.36, metal=.82, coat=.7, coat_rough=.06); a('rim_dark', '#0b0b0c', rough=.5, metal=.2); a('bolt', '#4b4a48', rough=.42, metal=.9); a('brass', '#b08d4a', rough=.35, metal=1.); a('tread', '#0b0b0c', rough=.8); a('disc', '#a7a29b', rough=.34, metal=1., tex='lathe', tile=.02, nor=.8); a('disc_hat', '#7e7c79', rough=.62, metal=.6); a('caliper', '#77797b', rough=.5, metal=.7); a('caliper_m', '#0a3fae', rough=.30, coat=1., coat_rough=.03); a('pad', '#1b1a19', rough=.85); a('m_white', '#eef0f2', rough=.35, coat=.6); a('m_light', '#3f9fe0', rough=.35, coat=.6); a('m_navy', '#12315f', rough=.35, coat=.6); a('m_red', '#d8202c', rough=.35, coat=.6); a('mirror', '#f2f4f5', rough=.0, metal=1.)
    a('drl', '#e8eef0', tex='prism', tile=.008, nor=1.3, ctex=True, spec=.8, coat=.5, emit='#f4f8ff', power=drl, alpha=.72, blend='BLEND'); a('drl_edge', '#dfe6e9', rough=.05, coat=1., spec=.9, emit='#f4f8ff', power=drl*.5, alpha=.72, blend='BLEND'); a('lamp_seal', '#030303', rough=.45, spec=.12); a('drl_led', '#e4eaed', tex='ticks', tile=.006, nor=.6, spec=.8, coat=.6, emit='#f4f8ff', power=drl, alpha=.88, blend='BLEND'); a('lamp_mark', '#eef1f4', rough=.2, coat=.6, emit='#ffffff', power=max(drl*.6, .05)); a('laser_blue', '#1a55c4', rough=.26, coat=.6, coat_rough=.10); a('lamp_black', '#08090a', rough=.32, spec=.30); a('lamp_panel', '#2b2d2f', rough=.30, spec=.5, coat=.3, coat_rough=.15); a('lamp_floor', '#7c7f82', rough=.36, metal=.9); a('lamp_grey', '#4a4c4f', rough=.30, metal=.45, coat=.3); a('lamp_silver', '#cfd2d4', rough=.42, metal=.45, coat=.35, coat_rough=.12); a('lamp_pipe', '#dadde0', tex='ticks', tile=.006, nor=.7, metal=.6, coat=.8); a('lamp_glass', '#5a6064', rough=.03, coat=1., coat_rough=.01, spec=.7, alpha=.35, blend='BLEND')
    a('lamp_beam', '#eef2f6', rough=.25, emit='#fff6e8', power=beam); a('fog_refl', '#dfe2e4', rough=.07, metal=1., emit='#fff3e2', power=beam*.12); a('fog_rim', '#d3d5d6', rough=.36, metal=.85); a('lamp_refl', '#aeb3b6', rough=.16, metal=1.); a('chrome_dark', '#4a5056', rough=.12, metal=1.); a('print_dark', '#2d3a55', rough=.5)
    tl = float(os.environ.get('TAIL', 0)); R = dict(stint='#ff140c'); a('tail', '#c8140f', rough=.30, spec=.5, emap='glow_c.png', power=tl, **R); a('tail_flank', '#7d0d0b', rough=.26, spec=.5, emap='glow_c.png', power=tl*.2, **R); a('tail_line', '#b0130f', rough=.30, spec=.5, emit='#ff1a10', power=tl*.02, **R)
    a('brake', '#b0141b', rough=.30, spec=.5, emap='glow_c.png', power=float(os.environ.get('BRAKE', 0)), **R); a('plate', '#0c0d0f', rough=.38, spec=.5, coat=.3); a('plate_ink', '#e6e7e9', rough=.36, spec=.5)
    a('gap', '#010101', rough=1., spec=0.); a('wiper_rear', '#28292b', rough=.52, spec=.4, tex='grain', tile=.014, nor=.10); a('wiper', '#141517', rough=.44, spec=.4, tex='grain', tile=.032, nor=.14); a('rubber', '#0e0e0f', rough=.62, spec=.35); a('strip', '#0a0a0b', rough=.27, spec=.5); a('lip', '#0d0e0f', rough=.36, spec=.5)
    a('frit', '#070708', rough=.42, spec=.35); a('frit_rim', '#262524', rough=.5, spec=.4, coat=1., coat_rough=.01); a('heat', '#8d4a1a', rough=.5, spec=.4, coat=1., coat_rough=.01); a('glass_mark', '#a9acab', rough=.5, spec=.4, coat=1., coat_rough=.01)
    a('tail_dark', '#360c0f', rough=.40, spec=.5, emap='glow_c.png', power=tl*.35, **R); a('tail_bezel', '#47272d', rough=.55, spec=.3, **R); a('tail_reflex', '#fb1a26', tex='reflex', tile=(.0052, .0045), nor=.8, rough=.2, spec=.6, ctex=True, ormap=False, **R); a('tail_rib', '#a29d94', tex='ticks', tile=.0066, nor=1.8, rough=.18, metal=1., ormap=False); a('tail_bar', '#bdb8ae', rough=.30, metal=1.); a('tail_grid', '#aaa59c', tex='pillow', tile=.0092, nor=1.3, rough=.18, metal=1., ormap=False)
    a('exhaust', '#a19b95', rough=.26, metal=1.); a('exhaust_in', '#6e625a', rough=.32, metal=1.); a('exhaust_brown', '#6a5344', rough=.42, metal=.8); a('sensor_ring', '#45474a', rough=.27, spec=.9); a('sensor_cap', '#26272a', rough=.36, spec=.6)
    a('blinker', '#d9d4c6', rough=.30, spec=.6, coat=.5, coat_rough=.1, emit='#ff8a10', power=float(os.environ.get('BLINK', 0)))
    for k, c in (('glass', '#dfe9e4'), ('glass_rear', '#4a4f50'), ('glass_roof', '#3a3e40'), ('lens', '#f6f8f8'), ('lens_red', '#b01010')): M[k] = thin('X5_'+k, c)
    return M
