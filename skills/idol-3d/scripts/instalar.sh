#!/bin/sh
# Instala Idol en una carpeta: sh instalar.sh <carpeta>. Unos 5 GB de pesos + PyTorch. Se puede repetir: sigue donde se quedó.
# PY=/ruta/python usa un Python que ya tenga PyTorch y transformers (ahorra 1-5 GB).
set -e
D=${1:?carpeta}; mkdir -p "$D/w/dinov3" "$D/w/vae/vae"; cd "$D"; H=https://huggingface.co
[ -d sdk ] || git clone -q --depth 1 https://github.com/speridlabs/idol-sdk sdk
g() { [ -s "$2" ] && [ ! -f "$2.parte" ] && return; curl -fsSL --retry 4 -C - -o "$2.parte" "$H/$1" && mv "$2.parte" "$2"; }
g speridlabs/idol/resolve/main/config.json w/config.json
for f in denoiser decoder decoder_gs birefnet; do g speridlabs/idol/resolve/main/$f.safetensors w/$f.safetensors & done
g speridlabs/idol-turbo/resolve/main/idol_turbo_lora.safetensors w/turbo.safetensors & g speridlabs/idol-turbo/resolve/main/turbo.py turbo.py &
# Los dos lectores de imagen, de copias abiertas que respetan su licencia (los repos originales piden cuenta)
M=ddalcu/Idol-MLX-Serve-8bit/resolve/main/dinov3; for f in config.json LICENSE.md model.safetensors; do g $M/$f w/dinov3/$f & done
V=black-forest-labs/FLUX.2-klein-4B/resolve/main/vae; for f in config.json diffusion_pytorch_model.safetensors; do g $V/$f w/vae/vae/$f & done
wait
P="${PY:-python3}"; [ -d venv ] || "$P" -m venv venv
if [ -n "$PY" ]; then "$PY" -c "import site;print(site.getsitepackages()[0])" > "$(venv/bin/python -c 'import site;print(site.getsitepackages()[0])')/base.pth"
elif command -v nvidia-smi >/dev/null; then venv/bin/pip install -q torch torchvision
else venv/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu || venv/bin/pip install -q torch; fi
venv/bin/python -c "import transformers, accelerate" 2>/dev/null || venv/bin/pip install -q "transformers>=4.56" accelerate
venv/bin/pip install -q --no-deps "diffusers>=0.40" "tensordict>=0.8" plyfile xatlas trimesh fast-simplification pyvers orjson cloudpickle importlib_metadata zipp scikit-image lazy_loader tifffile imageio networkx
venv/bin/pip install -q scipy pillow tqdm safetensors einops
du -sh w; echo "Listo: $D/venv/bin/python genera.py $D salida imagen.png"
