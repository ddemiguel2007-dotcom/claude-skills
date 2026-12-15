---
name: react-three-rapier
description: Add physics to React Three Fiber scenes with @react-three/rapier (pmndrs/react-three-rapier, Rapier WASM): Physics world, RigidBody types, automatic and manual colliders, collision and sensor events, impulses and forces, joints, instanced rigid bodies, character controllers, debug view and performance. Use when a React / R3F / three.js web game or 3D scene needs physics, falling or stacking objects, a physics-based player, vehicles, ragdoll-ish joints, triggers, or when the user mentions rapier or react-three-rapier.
---

# @react-three/rapier

`npm i @react-three/rapier` (peer: `three`, `@react-three/fiber`, often `@react-three/drei`). Docs: the repo README (very complete) and https://pmndrs.github.io/react-three-rapier/ ; demos in `demo/src/examples/` of the repo. For exact APIs: `git clone --depth 1 https://github.com/pmndrs/react-three-rapier ~/.cache/skill-refs/react-three-rapier` and read `packages/react-three-rapier/readme.md` and the demos. Check the installed version's peer deps: majors track R3F majors (React 19 / R3F 9 need the latest major).

## Skeleton

```tsx
import { Canvas } from "@react-three/fiber";
import { Physics, RigidBody, CuboidCollider, RapierRigidBody } from "@react-three/rapier";
import { Suspense, useRef } from "react";

export default function App() {
  return (
    <Canvas shadows camera={{ position: [0, 5, 10] }}>
      <Suspense>{/* Rapier WASM loads async */}
        <Physics gravity={[0, -9.81, 0]} debug={false}>
          <RigidBody type="fixed"><mesh receiveShadow><boxGeometry args={[20, 0.5, 20]} /><meshStandardMaterial /></mesh></RigidBody>
          <Box />
        </Physics>
      </Suspense>
    </Canvas>
  );
}

function Box() {
  const body = useRef<RapierRigidBody>(null);
  return (
    <RigidBody ref={body} colliders="cuboid" restitution={0.3} position={[0, 5, 0]}
      onCollisionEnter={({ other }) => console.log("hit", other.rigidBodyObject?.name)}>
      <mesh castShadow onClick={() => body.current?.applyImpulse({ x: 0, y: 5, z: 0 }, true)}>
        <boxGeometry /><meshStandardMaterial color="orange" />
      </mesh>
    </RigidBody>
  );
}
```

## Essentials

- `RigidBody type`: `"dynamic"` (default), `"fixed"`, `"kinematicPosition"` (move with `setNextKinematicTranslation`), `"kinematicVelocity"`.
- Auto colliders from child meshes: `colliders="cuboid" | "ball" | "hull" | "trimesh" | false`. `trimesh` only for static geometry; dynamic bodies want `hull` or primitives. Set `colliders={false}` and add `CuboidCollider args={[hx,hy,hz]}` (half extents), `BallCollider args={[r]}`, `CapsuleCollider args={[halfHeight, r]}`, `CylinderCollider`, `ConvexHullCollider`, `TrimeshCollider`, `HeightfieldCollider` manually for control.
- Ref API (RapierRigidBody): `applyImpulse`, `addForce`, `applyTorqueImpulse`, `setLinvel`, `linvel()`, `translation()`, `rotation()`, `setTranslation(v, wake)`, `lockRotations`, `setEnabledRotations`. Positions are `{x,y,z}` objects.
- Props: `mass`, `density`, `friction`, `restitution`, `linearDamping`, `angularDamping`, `gravityScale`, `ccd` (fast objects), `lockRotations`, `enabledRotations={[false,true,false]}`, `canSleep`, `userData`, `collisionGroups` / `solverGroups` via `interactionGroups(memberships, filters)`.
- Events: `onCollisionEnter/Exit`, `onContactForce`, `sensor` colliders with `onIntersectionEnter/Exit` for triggers.
- Many bodies: `InstancedRigidBodies` with `instances` array + `instancedMesh`.
- Joints: `useFixedJoint`, `useSphericalJoint`, `useRevoluteJoint`, `usePrismaticJoint`, `useRopeJoint`, `useSpringJoint` (pass two body refs + anchors).
- Per-step logic: `useBeforePhysicsStep` / `useAfterPhysicsStep`; raw world via `const { world, rapier } = useRapier()` (raycasts: `world.castRay(new rapier.Ray(o, d), maxToi, true)`).
- Character controller: `world.createCharacterController(0.01)` + `computeColliderMovement` on a kinematicPosition body with a capsule collider (see demos), or drei/ecctrl-style packages built on this.
- `<Physics timeStep={1/60}>` (or `"vary"`), `paused`, `interpolate`. Set `debug` to see colliders.
- Don't set mesh `position` on children to move a dynamic body; move the RigidBody. React re-renders reset transforms only on mount.
