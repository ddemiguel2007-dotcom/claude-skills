"""Foto de control de un .glb desde 4 lados. Uso: blender -b --factory-startup --python foto.py -- a.glb salida.png"""
import bpy, sys, math; from mathutils import Vector
g, o = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g)
obs = [x for x in bpy.data.objects if x.type == "MESH"]; pts = [x.matrix_world @ Vector(c) for x in obs for c in x.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); T = max(hi - lo); cen = (lo + hi) / 2
s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 16; s.cycles.use_denoising = False; s.render.resolution_x = 1600; s.render.resolution_y = 420; s.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .75, .78, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
piv = []
for i in range(4):
    e = bpy.data.objects.new("e", None); s.collection.objects.link(e); e.location = (i * T * 1.35, 0, 0); e.rotation_euler = (0, 0, math.radians(i * 90 + 25)); piv.append(e)
    for x in obs:
        if x.parent and i == 0: x.parent = None
        c = x.copy(); s.collection.objects.link(c); c.parent = e; c.matrix_local = x.matrix_world.copy(); c.location -= Vector((cen.x, cen.y, cen.z))
for x in obs: x.hide_render = True
l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = 2; l.rotation_euler = (.7, .3, .4); s.collection.objects.link(l)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = T * 5.5; k = bpy.data.objects.new("c", c); s.collection.objects.link(k); k.location = (T * 1.35 * 1.5, -T * 6, T * 1.6); k.rotation_euler = (math.radians(75), 0, 0); s.camera = k; c.clip_end = 100
s.render.filepath = o; bpy.ops.render.render(write_still=True)
