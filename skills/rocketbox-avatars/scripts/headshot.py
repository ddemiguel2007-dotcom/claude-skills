import bpy, sys, math, mathutils
argv = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
arm = next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
arm.animation_data.action = bpy.data.actions.get('idle_neutral_01')
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
sc=bpy.context.scene; sc.frame_set(40)
dg=bpy.context.evaluated_depsgraph_get(); ae=arm.evaluated_get(dg)
head=(ae.matrix_world @ ae.pose.bones['Bip01 Head'].matrix).translation
sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=False; sc.cycles.device='CPU'
sc.render.film_transparent=True; sc.render.resolution_x=200; sc.render.resolution_y=230
sc.view_settings.view_transform='AgX'
cam=bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
tgt=mathutils.Vector((head.x, head.y, head.z+0.02))
cam.location=tgt+mathutils.Vector((0.28,-1.6,0.06)); cam.data.lens=70
d=(tgt-cam.location); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def light(name, loc, energy, size, color):
    L=bpy.data.lights.new(name,'AREA'); L.energy=energy; L.size=size; L.color=color
    o=bpy.data.objects.new(name,L); sc.collection.objects.link(o); o.location=tgt+mathutils.Vector(loc)
    o.rotation_euler=(tgt-o.location).to_track_quat('-Z','Y').to_euler()
light('key',(0.9,-1.2,0.6),60,0.8,(1,0.95,0.88)); light('fill',(-1.0,-0.9,0.1),18,1.2,(0.85,0.9,1)); light('rim',(0.2,1.0,0.5),40,0.6,(0.9,0.95,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0.25
sc.render.filepath=argv[1]; bpy.ops.render.render(write_still=True)
