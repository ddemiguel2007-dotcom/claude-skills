---
name: idol-3d
description: Turn a single picture of an object (photo, render or generated image) into a real 3D model with Idol by Speridlabs, a free Apache-2.0 image-to-3D model, and convert its Gaussian splat into a normal textured GLB for three.js, React Three Fiber, Blender, Unity or Godot. Works offline on a CPU-only machine (about 5 minutes per object) and in seconds on an NVIDIA GPU. Use whenever a 3D object, prop, piece of furniture, toy, evidence item, product or decoration is needed and no good free model exists, or when the user mentions Idol, image to 3D, photo to 3D, or asks for a 3D version of something in a picture. Convierte una foto en un objeto 3D.
---

# Idol: una foto → objeto 3D

Modelo: https://huggingface.co/speridlabs/idol · código: https://github.com/speridlabs/idol-sdk (ambos Apache 2.0).
Una imagen de **un solo objeto** entra; sale una nube de puntos 3D (Gaussian splat, `.ply`) con los lados que la foto no enseña. No acepta texto.
Los juegos y webs con luces y sombras necesitan una malla: `malla.py` la crea (GLB con textura).

No confundir con `yiyuzhuang/IDOL`, que es otra cosa (personas).

## Cuándo usarlo
1. Antes, mira si existe un modelo CC0 ya hecho (Poly Haven, ambientCG): tendrá mejor malla y materiales.
2. Idol es para lo que no existe: el objeto concreto de una historia, algo raro, el producto o el juguete de una foto.
3. Personas: no. Usa la skill `rocketbox-avatars`; Idol no da esqueleto ni cara animable.

## Uso
```bash
sh scripts/instalar.sh /ruta/idol            # una vez; ~5 GB de pesos + PyTorch. PY=/otro/venv/bin/python para reutilizar un PyTorch
/ruta/idol/venv/bin/python scripts/genera.py /ruta/idol salida objeto1.png objeto2.webp
/ruta/idol/venv/bin/python scripts/malla.py salida/objeto1.ply objeto1.glb --caras 8000 --tex 1024 --alto 0.35
blender -b --factory-startup --python scripts/foto.py -- objeto1.glb control.png     # 4 vistas; MÍRALA siempre
npx @gltf-transform/cli optimize objeto1.glb final.glb --compress meshopt --texture-compress webp
```
- `--mode synthetic` (por defecto) para renders e imágenes generadas; `--mode real` para fotos.
- `--alto` = altura real en metros. `--giro` = grados de giro; con 0 el lado de la foto mira más o menos a +Z. `--metal 1 --rugosidad .3` para latón o acero.
- Pasa varias imágenes a la vez: se carga el modelo una sola vez. Lo ya hecho se salta.
- Sin GPU: 5 pasos (idol-turbo), ~42 s por paso en 4 núcleos con AMX/AVX-512, ~4,5 min por objeto, ~8 GB de RAM. Lánzalo en segundo plano y de uno en uno.
- Con GPU NVIDIA (≥8 GB): 50 pasos, de 7 a 50 s.

## Qué imagen darle
- Un objeto entero, sin cortar, en vista de tres cuartos, un poco desde arriba, luz suave y fondo liso o transparente (si no, el modelo quita el fondo).
- Sin reflejos fuertes ni sombras duras: la luz de la foto se queda pintada en la textura.
- Salen bien: objetos macizos (baúles, botas, cajas, herramientas, sillones). Salen regular: mimbre, rejas, cables, cristal, hojas y texto pequeño.
- Si algo se inventa mal (un asa de más), cambia `--seed` o la foto.
- Usa fotos propias, con licencia libre o generadas. No objetos de marca para algo comercial.

## Detalles que cuestan caros si no se saben
- Los repos oficiales de los dos lectores de imagen (`facebook/dinov3-...`, `black-forest-labs/FLUX.2-dev`) piden cuenta. `instalar.sh` usa copias abiertas: DINOv3 redistribuido **con su licencia** (`w/dinov3/LICENSE.md`; permite uso comercial, prohíbe usos militares) y el VAE idéntico de FLUX.2-klein-4B (Apache 2.0).
- En CPU: los pesos fp16 se pasan a bf16 (mucho más rápido) y `deform_conv2d` va en PyTorch puro, para no depender de torchvision.
- El PLY guarda la Y hacia abajo (convención 3DGS); `malla.py` ya la endereza.
- `malla.py` rellena el interior y cierra agujeros: un cristal o una rejilla quedarán macizos.
- Para un visor de splats, el `.ply` sirve tal cual; pero no recibe luces ni sombras de la escena.

Créditos que hay que poner: Idol (Speridlabs, Apache 2.0) e Idol Turbo (Apache 2.0).

Si `malla.py` deja huecos, usa `--votos 21 --iso .12` (así se arregló una bota). Si rellena un hueco que debe existir (una taza, un cesto), sube `--votos` a 26.
`--espejo` saca el reflejo: el otro zapato o guante del par.
Los objetos rojos o cromados con brillos fuertes (una batidora, por ejemplo) suelen salir rotos por detrás: mira siempre las cuatro caras con `foto.py` y descarta los que no valgan.
