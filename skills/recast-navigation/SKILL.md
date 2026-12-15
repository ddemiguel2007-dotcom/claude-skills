---
name: recast-navigation
description: Navmesh generation and pathfinding with Recast & Detour (recastnavigation/recastnavigation, C++), including tiled and streamed navmeshes (DetourTileCache), dynamic obstacles, crowd simulation and local avoidance (DetourCrowd), off-mesh links and area costs, plus the JavaScript/three.js port recast-navigation-js. Use when NPCs or agents need to walk around 3D level geometry, when building or debugging a navmesh pipeline in a C++ engine or a web game, tuning agent radius/height/climb/slope, or when Godot/Unity/Unreal navigation (which use Recast internally) needs its parameters explained.
---

# Recast & Detour

Recast builds a navmesh from triangle soup; Detour loads it and answers queries (paths, raycasts, nearest point); DetourCrowd moves many agents with avoidance; DetourTileCache streams tiles and handles temporary obstacles. ZLib license, C++98, no dependencies.

## Ground truth

`git clone --depth 1 https://github.com/recastnavigation/recastnavigation ~/.cache/skill-refs/recastnavigation`, then read:
- `Docs/_2_BuildingAndIntegrating.md` (build/integration), the other `Docs/*.md`, https://recastnav.com (Doxygen API).
- `RecastDemo/Source/Sample_SoloMesh.cpp`: canonical single-mesh build, step by step. `Sample_TileMesh.cpp`: tiled. `Sample_TempObstacles.cpp`: TileCache + obstacles. `NavMeshTesterTool.cpp`: queries. `CrowdTool.cpp`: crowds. Copy from these rather than writing the pipeline from memory.

## Integrate

CMake: add as subdirectory / FetchContent and link `RecastNavigation::Recast`, `RecastNavigation::Detour` (+ `DetourCrowd`, `DetourTileCache`, `DebugUtils` as needed); or just compile the module folders' sources.

## Build pipeline (Sample_SoloMesh order)

1. `rcConfig`: `cs` cell size (≈ agentRadius/2..3), `ch` cell height (≈ cs/2), `walkableSlopeAngle`, `walkableHeight = ceil(agentHeight/ch)`, `walkableClimb = floor(agentMaxClimb/ch)`, `walkableRadius = ceil(agentRadius/cs)`, `maxEdgeLen`, `maxSimplificationError`, `minRegionArea`, `mergeRegionArea`, `maxVertsPerPoly` (6), `detailSampleDist/MaxError`. Note: config values are in voxels, not world units.
2. `rcCreateHeightfield` → `rcMarkWalkableTriangles` → `rcRasterizeTriangles`.
3. Filters: `rcFilterLowHangingWalkableObstacles`, `rcFilterLedgeSpans`, `rcFilterWalkableLowHeightSpans`.
4. `rcBuildCompactHeightfield` → `rcErodeWalkableArea` → (optional `rcMarkConvexPolyArea` for areas).
5. Regions: watershed (`rcBuildDistanceField` + `rcBuildRegions`, best quality), monotone (`rcBuildRegionsMonotone`, fastest, long thin polys) or layers (`rcBuildLayerRegions`, for tiles).
6. `rcBuildContours` → `rcBuildPolyMesh` → `rcBuildPolyMeshDetail`.
7. Set poly flags/areas, `dtCreateNavMeshData` → `dtNavMesh::init` → `dtNavMeshQuery::init(navmesh, maxNodes)`.

## Query

`findNearestPoly(pos, halfExtents, &filter, &ref, nearest)` → `findPath(startRef, endRef, start, end, &filter, polys, &npolys, max)` → `findStraightPath(...)` for waypoints. `dtQueryFilter` sets include/exclude flags and per-area costs. Detour coordinates are y-up float[3].

Crowd: `dtCrowd::init(maxAgents, maxAgentRadius, navmesh)`, `addAgent(pos, params)`, `requestMoveTarget(idx, polyRef, pos)`, `update(dt, nullptr)` every frame, read `getAgent(i)->npos`.

## Web

recast-navigation-js (`npm i recast-navigation @recast-navigation/three`): `await init()`, `threeToSoloNavMesh(meshes, config)` / `threeToTiledNavMesh`, `NavMeshQuery`, `Crowd`, `TileCache` with obstacles, helpers like `NavMeshHelper` for debug drawing. Check its README for current function names.

## Debugging

Empty navmesh → agent too big for `cs`/`walkableRadius`, wrong winding/up axis (Recast is y-up), slope too strict. Gaps at doors → agentRadius too large or cs too coarse. Agents stuck at tile borders → tiles not connected (same `tileSize`, `borderSize = walkableRadius + 3`).
