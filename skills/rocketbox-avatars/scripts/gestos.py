# Biblioteca de gestos común: blender -b --factory-startup --python gestos.py -- <avatar.fbx de referencia> <salida.glb> nombre=ruta.fbx:inicio:fin ...
# En glTF el giro de cada hueso es absoluto respecto a su padre, así que los mismos gestos valen para todos los personajes del mismo esqueleto.
import bpy, sys
argv = sys.argv[sys.argv.index("--") + 1:]
ref, out = argv[:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=ref)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
for o in list(bpy.data.objects):
    if o != arm: bpy.data.objects.remove(o)
arm.animation_data_create()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
CARA = ("Eye", "Lip", "Mouth", "Jaw", "Tongue", "Masseter", "Caninus", "Cheek", "Nose", "brow")
bpy.context.scene.render.fps = 30
for spec in argv[2:]:
    name, resto = spec.split("=", 1); f, t0, t1 = resto.rsplit(":", 2)
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.scene.render.fps = 30
    src = next(o for o in new if o.type == "ARMATURE"); sact = src.animation_data.action
    for fc in list(sact.fcurves):
        if fc.data_path == 'pose.bones["Bip01"].location' and fc.array_index in (0, 1): sact.fcurves.remove(fc)
    f0 = max(int(sact.frame_range[0]), int(float(t0) * 30)); f1 = min(int(sact.frame_range[1]), int(float(t1) * 30)); cons = []
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects: o.select_set(o == arm)
    bpy.ops.object.mode_set(mode="POSE"); bpy.ops.pose.select_all(action="DESELECT")
    for pb in arm.pose.bones:
        if pb.name not in src.pose.bones or any(c in pb.name for c in CARA): continue
        pb.bone.select = True
        c = pb.constraints.new("COPY_ROTATION"); c.target = src; c.subtarget = pb.name; c.target_space = c.owner_space = "WORLD"; cons.append((pb, c))
        if pb.name == "Bip01 Pelvis":
            c = pb.constraints.new("COPY_LOCATION"); c.target = src; c.subtarget = pb.name; c.target_space = c.owner_space = "WORLD"; cons.append((pb, c))
    arm.animation_data.action = None
    bpy.ops.nla.bake(frame_start=f0, frame_end=f1, step=2, only_selected=True, visual_keying=True, clear_constraints=False, use_current_action=False, bake_types={"POSE"})
    bpy.ops.object.mode_set(mode="OBJECT")
    act = arm.animation_data.action; act.name = name
    for fc in act.fcurves:
        for k in fc.keyframe_points: k.co.x -= f0; k.interpolation = "LINEAR"
    for pb, c in cons: pb.constraints.remove(c)
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    tr = arm.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 0, act)
    for o in new: bpy.data.objects.remove(o)
    bpy.data.actions.remove(sact); print("GESTO", name, f1 - f0)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_frame_step=2,
    export_optimize_animation_size=True, export_def_bones=True, export_yup=True, export_skins=True)
print("LISTO", out)
