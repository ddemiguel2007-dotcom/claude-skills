---
name: rocketbox-avatars
description: Turn Microsoft Rocketbox rigged human avatars (MIT, 115 realistic adults, professions, children; FBX with Bip01 biped skeleton) into web-ready animated glTF/GLB for three.js / React Three Fiber, with Rocketbox mocap animations (idle, talking gestures, nervous, sad, deny...) retargeted correctly, compressed with gltf-transform, plus Blender-rendered headshot portraits. Use when the user wants realistic 3D people, characters, NPCs, suspects, avatars or crowds in a web or game scene and needs free, commercially usable assets, or mentions Rocketbox.
---

# Rocketbox avatars → animated GLB

Source: https://github.com/microsoft/Microsoft-Rocketbox (MIT; copy its license text into the app credits). Layout: `Assets/Avatars/{Adults,Professions,Children}/<Name>/Export/<Name>.fbx` (+ textures), animations in `Assets/Animations/...` as FBX.

## Get only what you need
The repo is huge. Use a partial clone and check out only the chosen paths:
```bash
git clone --filter=blob:none --no-checkout https://github.com/microsoft/Microsoft-Rocketbox rb && cd rb
git ls-tree -r --name-only HEAD | grep -E 'Avatars/.*/Export/.*\.fbx$'   # browse (don't use -l: it fetches blobs)
git sparse-checkout set --no-cone 'Assets/Avatars/Adults/Male_Adult_07' 'Assets/Animations/...' && git checkout
```

## Convert (Blender 4.x headless)
`apt install blender python3-numpy` (the FBX importer needs numpy).
```bash
blender -b --factory-startup --python scripts/convert.py -- Avatar.fbx out.glb m|f anim1.fbx anim2.fbx ...
gltf-transform optimize out.glb final.glb --compress meshopt --texture-compress webp --texture-size 1024
```
Key point, learned the hard way: the animation FBX files have a **different rest pose** than the avatar FBX. Copying fcurves/bone rotations directly gives T-poses and broken elbows. `convert.py` instead adds, per bone, a `COPY_ROTATION` constraint (world→world) from the animation armature (plus `COPY_LOCATION` on `Bip01 Pelvis`), bakes with `bpy.ops.nla.bake(visual_keying=True, clear_constraints=True)` into one NLA track per clip, and exports with `export_animation_mode='NLA_TRACKS'` so each clip keeps its own name. Verify by rendering a frame, not just by checking that export succeeded.

Result: ~1.3–1.6 MB per character with 5 clips after meshopt + WebP.

## Headshots
`blender -b --factory-startup --python scripts/headshot.py -- character.glb photo.png` renders a Cycles portrait (set `use_denoising=False` when OIDN is not available on CPU builds). Aim at the head bone z+0.02 m and crop afterwards.

## Use in React Three Fiber
```tsx
const { scene, animations } = useGLTF(url);
const model = useMemo(() => SkeletonUtils.clone(scene), [scene]);   // clone skinned meshes properly
const { actions } = useAnimations(animations, ref);
useEffect(() => { actions.idle_neutral_01?.reset().fadeIn(0.4).play(); }, [actions]);
```
Play a gesture once (`setLoop(LoopOnce)`, `clampWhenFinished`), cross-fade back to idle. Configure meshopt decoding in `useGLTF` (drei does it by default).

Rocketbox meshes are mid-poly (≈10–15k tris) with 2k textures: fine for 1–6 on screen on phones; for crowds, reduce texture size to 512 and share materials.
