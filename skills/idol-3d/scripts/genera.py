"""Idol: imagen(es) -> nube 3D (.ply). Con tarjeta NVIDIA usa el SDK tal cual; sin ella lo adapta a CPU con la versión rápida (idol-turbo).
Uso: genera.py <carpeta de instalar.sh> <carpeta salida> <imagen> [imagen...] [--mode synthetic|real] [--steps 5|50] [--seed 42] [--gaussians 196608]"""
import argparse, os, sys, time, types
import torch, torch.nn.functional as F
p = argparse.ArgumentParser(); p.add_argument("casa"); p.add_argument("salida"); p.add_argument("imagenes", nargs="+"); p.add_argument("--mode", default="synthetic"); p.add_argument("--steps", type=int, default=0, help="0 = 5 en CPU, 50 en GPU")
p.add_argument("--seed", type=int, default=42); p.add_argument("--gaussians", type=int, default=196608); p.add_argument("--hilos", type=int, default=os.cpu_count()); a = p.parse_args()
torch.set_num_threads(a.hilos); GPU = torch.cuda.is_available(); a.steps = a.steps or (50 if GPU else 5)
sys.path[:0] = [f"{a.casa}/sdk", a.casa]; W = f"{a.casa}/w"
def deform_conv2d(input, offset, weight, bias=None, stride=(1, 1), padding=(0, 0), dilation=(1, 1), mask=None):
    """Convolución deformable (v2) en PyTorch puro: evita compilar torchvision."""
    s = stride if isinstance(stride, tuple) else (stride,) * 2; q = padding if isinstance(padding, tuple) else (padding,) * 2
    B, C, H, W = input.shape; kh, kw = weight.shape[-2:]; oh, ow = offset.shape[-2:]; out = 0
    y0 = torch.arange(oh).view(1, oh, 1) * s[0] - q[0]; x0 = torch.arange(ow).view(1, 1, ow) * s[1] - q[1]
    for k in range(kh * kw):
        y = y0 + k // kw + offset[:, 2 * k]; x = x0 + k % kw + offset[:, 2 * k + 1]
        g = torch.stack([(2 * x + 1) / W - 1, (2 * y + 1) / H - 1], -1)
        v = F.grid_sample(input.float(), g.float(), mode="bilinear", padding_mode="zeros", align_corners=False)
        if mask is not None: v = v * mask[:, k:k + 1]
        out = out + F.conv2d(v, weight[:, :, k // kw, k % kw][:, :, None, None].float())
    return out if bias is None else out + bias.view(1, -1, 1, 1)
try: import torchvision.ops
except Exception:
    tv = types.ModuleType("torchvision"); tv.ops = types.ModuleType("torchvision.ops"); tv.ops.deform_conv2d = deform_conv2d; sys.modules["torchvision"] = tv; sys.modules["torchvision.ops"] = tv.ops
from idol import IdolPipeline
if not getattr(sys.modules.get("torchvision"), "__spec__", None): sys.modules.pop("torchvision", None); sys.modules.pop("torchvision.ops", None)
import idol.pipeline as ip
t0 = time.time(); log = lambda m: print(f"{time.time() - t0:6.1f}s {m}", flush=True)
P = IdolPipeline(W, device="cuda" if GPU else "cpu", image_encoders={"dinov3": f"{W}/dinov3", "flux2_vae": f"{W}/vae"})
for m in () if GPU else (P.denoiser, P.decoder, P.decoder_gs):  # fp16 -> bf16: la CPU lo acelera
    m.dtype = torch.bfloat16
    for x in m.modules():
        for q in list(x._parameters.values()):
            if q is not None and q.dtype == torch.float16: q.data = q.data.to(torch.bfloat16)
log("cargado")
from safetensors.torch import load_file
import turbo, huggingface_hub
huggingface_hub.hf_hub_download = lambda r, f, **k: f"{W}/turbo.safetensors"
if a.steps <= 12: turbo.patch_pipeline_for_turbo(P, "local"); cfg = 0.0
else: cfg = 3.0
os.makedirs(a.salida, exist_ok=True)
for im in a.imagenes:
    f = f"{a.salida}/{os.path.splitext(os.path.basename(im))[0]}"
    if os.path.exists(f + ".ply"): log(f"ya estaba {f}"); continue
    o = P(im, mode=a.mode, seed=a.seed, steps=a.steps, cfg_strength=cfg, num_gaussians=a.gaussians, verbose=True)
    o.preprocessed_image.save(f + "_vista.png"); o.save_ply(f + ".ply"); log(f"hecho {f}.ply")
