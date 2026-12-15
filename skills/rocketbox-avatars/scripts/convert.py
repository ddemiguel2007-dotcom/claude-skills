import bpy, sys, os
argv = sys.argv[sys.argv.index("--")+1:]
avatar, out, sex = argv[0], argv[1], argv[2]
anims = argv[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=avatar)
texdir = os.path.join(os.path.dirname(os.path.dirname(avatar)), "Textures")
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
for o in list(bpy.context.scene.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o)
# texturas
for img in bpy.data.images:
    p = os.path.join(texdir, os.path.basename(img.filepath))
    if os.path.exists(p): img.filepath = p; img.reload()
    else: print("MISSING", p)
for m in mesh.data.materials:
    nt = m.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.62
    # quitar especular (no existe en glTF metal/rough de forma útil)
    for l in list(nt.links):
        if l.to_node == bsdf and l.to_socket.name in ('Specular IOR Level', 'Specular', 'Roughness', 'Metallic'):
            nt.links.remove(l)
    bsdf.inputs['Metallic'].default_value = 0.0
    if 'opacity' in m.name:
        tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        m.blend_method = 'CLIP'; m.alpha_threshold = 0.4
# animaciones
arm.animation_data_create()
for old in list(bpy.data.actions): bpy.data.actions.remove(old)
bpy.context.scene.frame_start = 1
for a in anims:
    name = os.path.basename(a).split('.')[0][2:]   # m_idle_neutral_01 -> idle_neutral_01
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=a)
    new = [o for o in bpy.data.objects if o not in before]
    src = next(o for o in new if o.type == 'ARMATURE')
    sact = src.animation_data.action
    # sin desplazamiento horizontal de la raíz
    for fc in list(sact.fcurves):
        if fc.data_path == 'pose.bones["Bip01"].location' and fc.array_index in (0, 1):
            sact.fcurves.remove(fc)
    f0, f1 = int(sact.frame_range[0]), int(sact.frame_range[1])
    # reasignación: cada hueso copia la orientación en espacio mundo del hueso homónimo animado
    cons = []
    for pb in arm.pose.bones:
        if pb.name not in src.pose.bones: continue
        c = pb.constraints.new('COPY_ROTATION'); c.target = src; c.subtarget = pb.name
        c.target_space = 'WORLD'; c.owner_space = 'WORLD'; cons.append((pb, c))
        if pb.name in ('Bip01 Pelvis',):
            c2 = pb.constraints.new('COPY_LOCATION'); c2.target = src; c2.subtarget = pb.name
            c2.target_space = 'WORLD'; c2.owner_space = 'WORLD'; cons.append((pb, c2))
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects: o.select_set(o == arm)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    arm.animation_data.action = None
    bpy.ops.nla.bake(frame_start=f0, frame_end=f1, step=1, only_selected=True, visual_keying=True,
                     clear_constraints=False, use_current_action=False, bake_types={'POSE'})
    bpy.ops.object.mode_set(mode='OBJECT')
    act = arm.animation_data.action
    act.name = name; act.use_fake_user = True
    for pb, c in cons: pb.constraints.remove(c)
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
    tr = arm.animation_data.nla_tracks.new(); tr.name = name
    st = tr.strips.new(name, f0, act)
    for o in new: bpy.data.objects.remove(o)
    bpy.data.actions.remove(sact)
for o in list(bpy.data.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o)
for a in list(bpy.data.actions):
    if not any(s.action == a for t in arm.animation_data.nla_tracks for s in t.strips): bpy.data.actions.remove(a)
arm.animation_data.action = None
bpy.context.scene.render.fps = 30
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=88,
    export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True,
    export_def_bones=True, export_apply=False, export_yup=True, export_skins=True, export_morph=False)
print("DONE", out, [t.name for t in arm.animation_data.nla_tracks])
