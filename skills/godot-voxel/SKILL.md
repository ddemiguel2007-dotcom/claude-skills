---
name: godot-voxel
description: Volumetric voxel terrain in Godot 4 with Voxel Tools (Zylann/godot_voxel): Minecraft-style blocky worlds and smooth destructible terrain with LOD (Transvoxel), infinite paging around the player, procedural generators (noise, graph generator, custom scripts), saving with streams, in-game digging and building with VoxelTool, instancing foliage, and choosing between the module edition (custom Godot build) and the GDExtension edition. Use when the user wants voxel terrain, caves, overhangs, tunnels, destructible or editable ground, a block-building game, or mentions godot_voxel / Voxel Tools / VoxelTerrain / VoxelLodTerrain.
---

# Voxel Tools for Godot (godot_voxel)

Real-time editable 3D terrain with overhangs and tunnels, meshed in chunks. Heightmap terrain without caves → use Terrain3D instead.

## Ground truth

Docs: https://voxel-tools.readthedocs.io/en/latest/ (quick_start, getting_the_module, blocky_terrain, smooth_terrain, generators, streams, scripting, performance). Class reference in the repo: `git clone --depth 1 https://github.com/Zylann/godot_voxel ~/.cache/skill-refs/godot_voxel`, then `doc/classes/*.xml` (and `doc/source/`). Check names there: the project evolves continuously and old tutorials use renamed classes.

## Getting it

Two editions, same features:
- **Module**: a custom Godot editor + custom export templates from GitHub Releases ("Godot 4.x.x + Voxel Tools 1.x.x") or Actions builds. Most tested. You must export with those templates.
- **GDExtension**: add-on for official Godot 4.4.1+. Easier, newer, less tested.
In a cloud container neither can run the editor UI; you can still write scenes (.tscn) and scripts and run headless if the matching binary is downloaded.

## Building blocks

- Terrain node: `VoxelTerrain` (fixed LOD, blocky or smooth, best for blocky) or `VoxelLodTerrain` (smooth with LOD, large view distance, uses `VoxelMesherTransvoxel`).
- `VoxelViewer` node on the player/camera: terrain only loads around viewers. Nothing appears without one.
- Mesher: `VoxelMesherBlocky` + `VoxelBlockyLibrary` (models: cubes with tiles, custom meshes) using channel `CHANNEL_TYPE`; `VoxelMesherTransvoxel` using `CHANNEL_SDF` (negative = inside matter).
- Generator: `VoxelGeneratorNoise`, `VoxelGeneratorNoise2D`, `VoxelGeneratorFlat`, `VoxelGeneratorGraph` (node graph, fast, recommended for smooth), or a `VoxelGeneratorScript` (`_generate_block(out_buffer, origin, lod)`; runs on threads, keep it thread-safe).
- Stream (saving): `VoxelStreamSQLite` (recommended), region files. Without a stream, edits are lost when chunks unload.
- `VoxelInstancer` with `VoxelInstanceLibrary` to scatter foliage/rocks on smooth terrain.

## Editing in game

```gdscript
var vt: VoxelTool = terrain.get_voxel_tool()
var hit := vt.raycast(cam.global_position, -cam.global_transform.basis.z, 20.0)
if hit:
    # smooth terrain: dig a sphere
    vt.mode = VoxelTool.MODE_REMOVE
    vt.do_sphere(hit.position, 3.0)
    # blocky terrain: place block id 1 next to the hit face
    vt.channel = VoxelBuffer.CHANNEL_TYPE
    vt.set_voxel(hit.previous_position, 1)
```
Positions in VoxelTool are in the terrain's local voxel space; convert if the terrain node is transformed. Edits only work in loaded areas (`is_area_editable`).

## Common problems

Nothing visible → no VoxelViewer, no generator, or no material/library. Holes or seams on smooth LOD → check generator continuity and `VoxelLodTerrain` settings. Slow → lower view distance, use the graph generator, read the performance doc.
