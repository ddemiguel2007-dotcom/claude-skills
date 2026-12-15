---
name: terrain3d
description: Build editable heightmap terrains in Godot 4 with Terrain3D (TokisanGames/Terrain3D, a C++ GDExtension): install it, create the Terrain3D node and data directory, sculpt and paint, import heightmaps from Gaea, World Machine, World Creator, Unity, Unreal or HTerrain, set up up to 32 textures, foliage and mesh instancing, collision, navigation baking, holes and LOD, and drive it from GDScript or C# (height queries, procedural generation, runtime edits). Use when a Godot 4 project needs large outdoor terrain (64 m up to 65 km), when the user mentions Terrain3D, or asks how to make or script terrain in Godot.
---

# Terrain3D (Godot 4)

High-performance editable terrain: regions up to 65.5 km square, 32 textures, 10 mesh LODs, foliage instancing with LODs and shadow impostors, sculpting, holes, texture painting and detiling, color and wetness painting. Works with official Godot builds (GDExtension). MIT.

Not for overhangs, caves or destructible volumes: that is voxels (godot_voxel skill).

## Ground truth

Docs: https://terrain3d.readthedocs.io/en/stable/ . For exact API, clone the repo once (`git clone --depth 1 https://github.com/TokisanGames/Terrain3D ~/.cache/skill-refs/Terrain3D`) and read:
- `doc/api/class_terrain3d*.rst`: class reference (Terrain3D, Terrain3DData, Terrain3DAssets, Terrain3DMaterial, Terrain3DInstancer, Terrain3DCollision, Terrain3DRegion, Terrain3DUtil). Check method names and signatures here; they changed between 0.9 and 1.x.
- `doc/docs/`: introduction, installation, heightmaps, texture_prep, instancer, collision, navigation, programming_languages, troubleshooting.
- `project/demo/src/*.gd` (CodeGenerated, RuntimeNavigationBaker...): working scripts to copy from.
Check which Godot version each release supports in its release notes before installing.

## Install

AssetLib → search "Terrain3D" (TokisanGames, matching your Godot version) → install `addons` (and `demo`, useful to test) → Project Settings → Plugins → enable Terrain3D. Or unzip a release from GitHub Releases into the project. Run Godot from the console executable to see its errors. For your own scene: copy `addons/terrain_3d`, add a `Terrain3D` node, set `Data Directory` to an empty folder (one folder per terrain map), and save `Material` and `Assets` as `.tres` to share them.

## Scripting essentials

- `terrain.data` (Terrain3DData): height and control/color maps per region. `get_height(global_position)` for placing things on the ground (returns NaN over holes / outside regions); `import_images([height, control, color], global_position, offset, scale)` for procedural or imported maps; after editing maps directly call `update_maps()` (or pass update=true on the last region you add) so textures, meshes and collision refresh.
- `terrain.assets` (Terrain3DAssets): `Terrain3DTextureAsset` (albedo+height packed, normal+roughness packed: follow `texture_prep.md`, wrong packing is the usual "terrain looks wrong" cause) and `Terrain3DMeshAsset` for instancing.
- `terrain.instancer` (Terrain3DInstancer): add/remove foliage and rock transforms in code.
- Collision: modes in Terrain3DCollision (dynamic around the camera for big worlds, full for small ones). Physics queries need collision built around the query point.
- Navigation: bake with Terrain3D's tools (editor menu) or the runtime baker from the demo; it combines with NavigationRegion3D.
- Heightmaps: import via the Importer scene (`doc/docs/heightmaps.md`); EXR/R16 keep precision, 8-bit PNG gives terracing.
