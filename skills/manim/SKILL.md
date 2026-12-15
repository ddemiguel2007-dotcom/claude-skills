---
name: manim
description: Make math and explanatory animations in Python with 3Blue1Brown's manim (3b1b/manim, the `manimgl` package): scenes, shapes, LaTeX equations and transforms, graphs and coordinate systems, 3D scenes, updaters, camera moves, and rendering to MP4/GIF/PNG. Use when the user wants a 3Blue1Brown-style animation, an equation or concept explainer video, an animated graph or proof, or mentions manim / manimgl. Also explains the difference with Manim Community (`manim` package) so the right API is used.
---

# manim (3Blue1Brown edition, `manimgl`)

Two incompatible projects share the name:
- **manimgl** (3b1b/manim): Grant Sanderson's own version. `from manimlib import *`, CLI `manimgl`, OpenGL renderer, interactive window. `ShowCreation`, `Tex`, `InteractiveScene`.
- **Manim Community** (`pip install manim`): `from manim import *`, CLI `manim`, `Create`, `MathTex`. Better docs.
Pick one and never mix their APIs. This skill is for manimgl (the repo the user chose); if a project already uses `from manim import *`, follow Community conventions instead.

## Install

`pip install manimgl` (Python 3.7+). Needs ffmpeg, OpenGL, and for `Tex` a LaTeX distribution (texlive with standalone, amsmath, dvisvgm... ). Linux may need `libpango1.0-dev` and Cairo. In a headless container there is no display: wrap with `xvfb-run -a manimgl ...` (install `xvfb`) or render with `-w` and EGL if available. `Text` works without LaTeX.

## Ground truth

`git clone --depth 1 https://github.com/3b1b/manim ~/.cache/skill-refs/manim` and read `example_scenes.py` (OpeningManimExample, AnimatingMethods, TextExample, TexTransformExample, UpdatersExample, CoordinateSystemExample, GraphExample, SurfaceExample...) and `manimlib/` sources. Docs: https://3b1b.github.io/manim/ (partly outdated; trust the source).

## Render

```
manimgl scene.py MyScene -w          # write MP4 to videos/ (no window needed with xvfb)
manimgl scene.py MyScene -o          # write and open
manimgl scene.py MyScene -s          # skip to the end, last frame as image
manimgl scene.py MyScene -l | -m | --hd | --uhd     # quality; -r 1920x1080 --fps 60 for custom
manimgl scene.py MyScene -i          # GIF;  -t transparent background
manimgl scene.py MyScene -n 5        # start at animation 5
manimgl scene.py MyScene -e 12       # drop into IPython at line 12 (interactive dev)
```
Config overrides: `custom_config.yml` in the working dir (output dirs, LaTeX template, style).

## Scene skeleton

```python
from manimlib import *

class MyScene(Scene):           # InteractiveScene for mouse/keyboard editing
    def construct(self):
        eq = Tex(R"e^{i\pi} + 1 = 0", t2c={R"\pi": YELLOW})
        circle = Circle(color=BLUE).shift(LEFT * 3)
        self.play(Write(eq))
        self.play(ShowCreation(circle), eq.animate.to_edge(UP))
        self.play(TransformMatchingTex(eq, Tex(R"e^{i\pi} = -1")))
        self.wait()
```
Key pieces: `self.play(...)`, `.animate` chains, `run_time=`, `rate_func=`, `ValueTracker` + `add_updater`/`always_redraw` for live values, `Axes`/`NumberPlane` with `get_graph(func)`, `self.frame` for camera moves (`self.frame.animate.reorient(...)` in 3D), `VGroup`/`arrange`, `FadeIn/FadeOut`, `ReplacementTransform`.

## Workflow

Write a short storyboard (beats with durations), build one beat at a time, check with `-s` stills (look at the PNG) before rendering video, then render final with `--hd`. If timing must match narration or music, compute `run_time`s from the audio (librosa skill for beat times).
