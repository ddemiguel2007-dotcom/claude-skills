---
name: effekseer
description: Use Effekseer particle effects (effekseer/Effekseer, a designer-facing particle effect editor plus runtimes) in games: install the runtime plugin for Godot 4, Unity, Unreal, WebGL/three.js, Cocos2d-x or a native C++ engine (DirectX 9-12, Vulkan, Metal, OpenGL), import .efkefc effects, and play, stop, move, recolor and speed-control them from code (EffekseerEmitter3D / EffekseerEmitter2D in Godot). Use when the user mentions Effekseer, has .efkefc/.efk effect files, or wants editor-made particle effects (hits, explosions, magic, auras) playing in their game.
---

# Effekseer

Effekseer is a particle effect editor (desktop GUI) + runtimes that play its effects in engines. The effect itself is authored in the editor by a person; as an agent your job is usually integrating the runtime, loading `.efkefc` files (they reference textures/models/sounds by relative path: keep the folder together) and triggering them from game code.

Download the editor and runtimes from https://effekseer.github.io/en/ (releases). Use a release branch, not `master` of effekseer/Effekseer (master is the dev branch). Match runtime version to the editor version the effects were saved with.

## Engine runtimes

| Engine | Repo |
|---|---|
| Godot 4 | effekseer/EffekseerForGodot4 (Godot 3: EffekseerForGodot3) |
| Unity | effekseer/EffekseerForUnity |
| Unreal | effekseer/EffekseerForUE |
| Cocos2d-x | effekseer/EffekseerForCocos2d-x |
| DX Library | effekseer/EffekseerForDXLib |
| Web | effekseer/EffekseerForWebGL (works with three.js) |
| Native C++ | the runtime in effekseer/Effekseer `Dev/Cpp` (Effekseer + EffekseerRendererDX11/GL/Vulkan/Metal...) |

For exact APIs clone the runtime repo (`--depth 1` into `~/.cache/skill-refs/`) and read its docs and samples before writing code.

## Godot 4

Install the `addons/effekseer` folder from the EffekseerForGodot4 release, enable the plugin, reimport: `.efkefc` files become `EffekseerEffect` resources. API reference: `Docs/source/en/api-reference.md` and `how-to-use.md` in that repo.

```gdscript
var e := EffekseerEmitter3D.new()          # EffekseerEmitter2D for 2D
e.effect = preload("res://fx/Laser01.efkefc")
e.autofree = true                           # queue_free() when playback ends
add_child(e)
e.global_position = hit_point
e.play()
```
Other properties: `autoplay`, `paused`, `speed` (0..10), `color` (multiplies the effect), `target_position` (for homing effects). Methods include `play()`, `stop()`, `stop_root()`, `is_playing()`, `set_dynamic_input()` and `send_trigger()` for effects that use dynamic parameters/triggers. Check the api-reference for the version you installed.

## Native C++ (shape of the code)

Create `Effekseer::Manager`, a renderer for your graphics API (e.g. `EffekseerRendererGL::Renderer::Create`), set its loaders on the manager, load `Effekseer::Effect::Create(manager, u"path.efkefc")`, `manager->Play(effect, pos)` returns a handle; each frame `manager->Update()`, set camera/projection on the renderer, then `BeginRendering` / `manager->Draw()` / `EndRendering`. Copy the samples in `Examples/` of the main repo for your API.
