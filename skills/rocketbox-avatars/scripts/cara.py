# Personaje con cara completa (sin animaciones): blender -b --factory-startup --python cara.py -- <X_facial.fbx> <salida.glb>
# Conserva las 14 posiciones de boca (visemas) y las expresiones que usa la app; cuerpo y cabeza van en mallas distintas
# para que las formas de la cara solo pesen en la cabeza. Los gestos van aparte (gestos.py), comunes a todos.
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
avatar, out = argv[:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=avatar)
texdir = os.path.join(os.path.dirname(os.path.dirname(avatar)), "Textures")
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH")
for img in bpy.data.images:
    p = os.path.join(texdir, os.path.basename(img.filepath.replace("\\", "/")))
    if os.path.exists(p): img.filepath = p; img.reload()
    else: print("MISSING", p)
for m in mesh.data.materials:
    nt = m.node_tree; bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for l in list(nt.links):
        if l.to_node == bsdf and l.to_socket.name in ("Specular IOR Level", "Specular", "Roughness", "Metallic"): nt.links.remove(l)
    bsdf.inputs["Roughness"].default_value = .55 if "head" in m.name else .72
    bsdf.inputs["Metallic"].default_value = 0
    if "opacity" in m.name:
        tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"]); m.blend_method = "CLIP"; m.alpha_threshold = .4

# --- formas de la cara
V = {"PP": "01_PP", "FF": "02_FF", "TH": "03_TH", "DD": "04_DD", "KK": "05_KK", "CH": "06_CH", "SS": "07_SS", "NN": "08_nn", "RR": "09_RR", "AA": "10_aa", "EE": "11_E", "II": "12_I", "OO": "13_O", "UU": "14_U"}
MIX = {k: ["AA_VI_" + v] for k, v in V.items()}
MIX.update({
    "parpado": ["AK_09_EyeBlinkLeft", "AK_10_EyeBlinkRight"], "ceno": ["AK_01_BrowDownLeft", "AK_02_BrowDownRight"],
    "pena": ["AK_03_BrowInnerUp"], "cejaI": ["AK_04_BrowOuterUpLeft"], "cejaD": ["AK_05_BrowOuterUpRight"],
    "entorna": ["AK_19_EyeSquintLeft", "AK_20_EyeSquintRight"], "abre": ["AK_21_EyeWideLeft", "AK_22_EyeWideRight"],
    "mejilla": ["AK_07_CheekSquintLeft", "AK_08_CheekSquintRight"], "tristeza": ["AK_30_MouthFrownLeft", "AK_31_MouthFrownRight"],
    "aprieta": ["AK_36_MouthPressLeft", "AK_37_MouthPressRight"], "sonrisa": ["AK_44_MouthSmileLeft", "AK_45_MouthSmileRight"],
    "mandibula": ["AK_25_JawOpen"], "lado": ["AK_33_MouthLeft"], "nariz": ["AK_50_NoseSneerLeft", "AK_51_NoseSneerRight"],
})
kb = mesh.data.shape_keys.key_blocks
for k in kb: k.value = 0
base = [v.co.copy() for v in kb[0].data]
nuevas = {}
for n, src in MIX.items():
    acc = [c.copy() for c in base]
    for s in src:
        if s not in kb: print("FALTA", s); continue
        for i, v in enumerate(kb[s].data):
            d = v.co - base[i]
            if d.length_squared > 1e-10: acc[i] += d
    nuevas[n] = acc
mesh.shape_key_clear()
for i, v in enumerate(mesh.data.vertices): v.co = base[i]
mesh.shape_key_add(name="base", from_mix=False)
for n, acc in nuevas.items():
    k = mesh.shape_key_add(name=n, from_mix=False)
    k.data.foreach_set("co", [c for v in acc for c in v])

# --- separar cuerpo y cara
bpy.context.view_layer.objects.active = mesh
for o in bpy.data.objects: o.select_set(o == mesh)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.separate(type="MATERIAL"); bpy.ops.object.mode_set(mode="OBJECT")
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    ks = o.data.shape_keys; n = o.data.materials[0].name if o.data.materials else ""
    if len(o.data.materials) > 1:
        used = {p.material_index for p in o.data.polygons}; n = o.data.materials[min(used)].name
    o.name = "cuerpo" if "body" in n else "cara" if "head" in n else "pelo"
    mueve = max((v.co - b.co).length for k in ks.key_blocks[1:] for v, b in zip(k.data, ks.key_blocks[0].data))
    print("MALLA", o.name, len(o.data.vertices), "mov", round(mueve, 3))
    if o.name == "cuerpo" or mueve < 1e-4: o.shape_key_clear()
for o in list(bpy.data.objects):
    if o.type == "EMPTY": bpy.data.objects.remove(o)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
if arm.animation_data: arm.animation_data_clear()
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="AUTO", export_animations=False, export_def_bones=True,
    export_yup=True, export_skins=True, export_morph=True, export_morph_normal=True, export_morph_tangent=False, export_apply=False)
print("LISTO", out)
