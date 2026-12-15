---
name: jolt-physics
description: Rigid body, soft body, character, vehicle and ragdoll physics with Jolt Physics (C++17, github.com/jrouwe/JoltPhysics), directly in C++, through Godot 4.4+ (where Jolt is a built-in 3D physics engine), or on the web through JoltPhysics.js. Use when a game or simulation needs 3D physics with Jolt, when integrating Jolt into a C++ engine with CMake, choosing between rigid-body and virtual characters, setting up collision layers and broad phase layers, deterministic or multithreaded physics, vehicles, ragdolls, soft bodies or collision queries (ray casts, shape casts, sensors), or debugging a Jolt crash or tunneling.
---

# Jolt Physics

Multi-core rigid/soft body physics and collision detection (used in Horizon Forbidden West, Death Stranding 2). Deterministic, designed for background loading and queries running in parallel with the simulation.

## Pick the route first

- **Godot 4.4+**: Jolt ships built in. Project Settings → Physics → 3D → Physics Engine = `Jolt Physics`. Then use normal Godot nodes (RigidBody3D, CharacterBody3D, Area3D, joints). No C++ needed.
- **Web / JavaScript**: use JoltPhysics.js (`npm i jolt-physics`, repo jrouwe/JoltPhysics.js), a WASM build with the same API names.
- **C++ engine / custom app**: integrate the library (below).

## Ground truth

Read the source, not memory: `git clone --depth 1 https://github.com/jrouwe/JoltPhysics ~/.cache/skill-refs/JoltPhysics` (skip if present), then:
- `HelloWorld/HelloWorld.cpp`: the minimal complete setup; copy its structure.
- `Docs/Architecture.md` and https://jrouwe.github.io/JoltPhysics/ : concepts (bodies, shapes, layers, locking, determinism).
- `Samples/Tests/<Area>/`: a working sample for almost every feature (Character, Vehicle, Ragdoll, SoftBody, Constraints...). Grep there before writing a feature.
- `AGENTS.md` in the repo: build and test commands if you are changing Jolt itself.

## C++ integration

CMake (the CMake root is `Build/`):
```cmake
include(FetchContent)
FetchContent_Declare(JoltPhysics GIT_REPOSITORY https://github.com/jrouwe/JoltPhysics GIT_TAG <release tag> SOURCE_SUBDIR Build)
set(TARGET_UNIT_TESTS OFF CACHE BOOL "" FORCE)  # also TARGET_SAMPLES/TARGET_VIEWER OFF (they need Vulkan/DX)
FetchContent_MakeAvailable(JoltPhysics)
target_link_libraries(game PRIVATE Jolt)
```
Link the `Jolt` target so its compile definitions (JPH_DOUBLE_PRECISION, JPH_CROSS_PLATFORM_DETERMINISTIC, JPH_DEBUG_RENDERER, object stream...) propagate. Library and app compiled with different JPH_* defines is the #1 cause of mysterious crashes.

Startup order (HelloWorld): `RegisterDefaultAllocator()` → `Factory::sInstance = new Factory()` → `RegisterTypes()` → `TempAllocatorImpl` (e.g. 10 MB) → `JobSystemThreadPool(cMaxPhysicsJobs, cMaxPhysicsBarriers, threads)` → your `BroadPhaseLayerInterface`, `ObjectVsBroadPhaseLayerFilter`, `ObjectLayerPairFilter` → `PhysicsSystem::Init(maxBodies, numBodyMutexes(0=auto), maxBodyPairs, maxContactConstraints, ...)`.

Bodies: `BodyInterface &bi = physics_system.GetBodyInterface();` `bi.CreateAndAddBody(BodyCreationSettings(shape, pos, rot, EMotionType::Dynamic, Layers::MOVING), EActivation::Activate)`. Static floor uses `EMotionType::Static` + a non-moving layer. After adding many bodies at load, call `OptimizeBroadPhase()` once.

Step: `physics_system.Update(dt, collisionSteps, &temp_allocator, &job_system)`; use a fixed dt (1/60) and one collision step per 1/60 s of dt.

Shutdown in reverse: remove/destroy bodies, `UnregisterTypes()`, delete `Factory::sInstance`.

## Rules that save time

- Bodies do NOT auto-wake when created or when neighbors are removed: pass `EActivation::Activate` or call `ActivateBody`.
- Shapes are ref-counted (`RefConst<Shape>`); build them from `*ShapeSettings::Create()` and check `.HasError()`.
- Contact listener callbacks run on job threads: no locking body interface inside them (use `GetBodyInterfaceNoLock` carefully), keep them cheap and thread-safe.
- Fast small objects tunneling: set `EMotionQuality::LinearCast` on them.
- Characters: `Character` (rigid body, cheapest, best interaction with dynamics) vs `CharacterVirtual` (no body, moves by collision checks outside the step, more control: walking stairs, sticking to floor). Most player controllers want CharacterVirtual.
- Vehicles: `VehicleConstraint` with `WheeledVehicleController` / `TrackedVehicleController` / `MotorcycleController` (see `Samples/Tests/Vehicle`).
- Determinism across platforms needs `CROSS_PLATFORM_DETERMINISTIC=ON` and same inputs/order of operations.
- Large worlds: `DOUBLE_PRECISION=ON` (RVec3 positions).
