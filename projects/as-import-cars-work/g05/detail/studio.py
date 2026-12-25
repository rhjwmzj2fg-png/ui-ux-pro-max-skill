# Простой дневной свет для проверочных кадров салона.
import os, bpy
from mathutils import Vector
def setup(sc, sky=None):
    sky = float(os.environ.get('SKY', .7)) if sky is None else sky
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = .38; e[0].color = (.05, .05, .052, 1); e[1].position = 1.; e[1].color = (.42, .43, .45, 1); q = rp.color_ramp.elements.new(.47); q.color = (.55, .54, .52, 1); q = rp.color_ramp.elements.new(.52); q.color = (1.5, 1.55, 1.62, 1); q = rp.color_ramp.elements.new(.66); q.color = (1.1, 1.12, 1.16, 1); q = rp.color_ramp.elements.new(.70); q.color = (.4, .41, .43, 1); bg.inputs[1].default_value = sky
    def area(loc, tgt, size, en, col=(1, 1, 1)):
        l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = en; l.color = col; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((1.6, -1.5, 1.55), (.95, 0, 1), (1.2, .5), 16); area((1.6, 1.5, 1.55), (.95, 0, 1), (1.2, .5), 16); area((2.6, 0, 1.9), (.95, 0, .95), (1.1, .5), 14)
