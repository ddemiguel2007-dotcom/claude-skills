"""Nube de Idol (.ply) -> objeto 3D normal con textura (.glb) para three.js, Blender, Unity o Godot.
Uso: malla.py <entrada.ply> <salida.glb> [--caras 8000] [--tex 1024] [--res 224] [--alto metros] [--rugosidad .7] [--metal 0] [--giro grados: 0 = el lado de la foto mira a +Z] [--votos 24: de 26; menos = rellena más]
Superficie cerrada (relleno por dentro), UV con xatlas y color horneado desde los puntos. Y hacia arriba, base en y=0, centrado."""
import argparse, io, numpy as np, trimesh, xatlas, fast_simplification
from plyfile import PlyData; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from skimage.measure import marching_cubes; from PIL import Image
p = argparse.ArgumentParser(); p.add_argument("ply"); p.add_argument("glb")
for k, d in (("caras", 8000), ("tex", 1024), ("res", 224), ("votos", 24)): p.add_argument("--" + k, type=int, default=d)
for k, d in (("alto", 0), ("rugosidad", .7), ("metal", 0), ("giro", 0), ("iso", .35)): p.add_argument("--" + k, type=float, default=d)
p.add_argument("--espejo", action="store_true", help="refleja: el otro zapato del par"); a = p.parse_args(); v = PlyData.read(a.ply)["vertex"].data
g = lambda *n: np.stack([v[k] for k in n], 1).astype(np.float32)
op = 1 / (1 + np.exp(-v["opacity"])); ok = op > .12
X = g("x", "y", "z")[ok] * [1, -1, -1]          # el PLY guarda la Y hacia abajo (visores 3DGS); aquí, Y hacia arriba
C = np.clip(.5 + .28209479 * g("f_dc_0", "f_dc_1", "f_dc_2")[ok], 0, 1); op = op[ok]; esc = np.exp(g("scale_0", "scale_1", "scale_2")[ok])
# --- volumen: cada punto se reparte a lo largo de sus ejes para no dejar agujeros
q = g("rot_0", "rot_1", "rot_2", "rot_3")[ok]; q /= np.linalg.norm(q, axis=1, keepdims=True); w, x, y, z = q.T
R = np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w), 2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w), 2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], 1).reshape(-1, 3, 3)
R = R * np.array([1, -1, -1])[None, :, None]
lo = X.min(0) - .03; h = (X.max(0) - lo + .03).max() / a.res; dim = np.ceil((X.max(0) + .03 - lo) / h).astype(int) + 1; D = np.zeros(dim, np.float32)
for i, j, k in np.ndindex(3, 3, 3):
    o = np.array([i, j, k]) - 1.; P = X + np.einsum("nij,nj->ni", R, esc * o * 1.1); I = np.round((P - lo) / h).astype(int); m = ((I >= 0) & (I < dim)).all(1)
    np.add.at(D, tuple(I[m].T), op[m] * np.exp(-.6 * (o @ o)))
D = nd.gaussian_filter(D, .9); S = D > a.iso
S = nd.binary_closing(np.pad(S, 4), iterations=2)
# dentro = casi cualquier dirección choca con la superficie (cierra las caras traseras, donde la nube es más fina)
m2 = [k + k % 2 for k in S.shape]; H = np.zeros(m2, bool); H[:S.shape[0], :S.shape[1], :S.shape[2]] = S | (np.pad(D, 4) > a.iso * .4); H = H.reshape(m2[0] // 2, 2, m2[1] // 2, 2, m2[2] // 2, 2).any((1, 3, 5)); voto = np.zeros(H.shape, np.uint8)
def mueve(A, d):
    B = np.zeros_like(A)
    if (np.abs(d) >= A.shape).any(): return B
    B[tuple(slice(max(0, k), n_ + min(0, k)) for k, n_ in zip(d, A.shape))] = A[tuple(slice(max(0, -k), n_ + min(0, -k)) for k, n_ in zip(d, A.shape))]; return B
for d in np.ndindex(3, 3, 3):
    d = np.array(d) - 1
    if not d.any(): continue
    A = H.copy(); paso = d.copy()
    while np.abs(paso).max() < max(H.shape): A |= mueve(A, paso); paso = paso * 2
    voto += mueve(A, d)
den = nd.binary_opening((voto >= a.votos) | H, iterations=1) & (voto >= a.votos)
S |= nd.zoom(den, 2, order=0)[:S.shape[0], :S.shape[1], :S.shape[2]]; S = nd.binary_fill_holes(S); S = nd.binary_closing(S, iterations=2)
L, n = nd.label(S, np.ones((3, 3, 3)))
if n > 1: t = np.bincount(L.ravel()); t[0] = 0; S = np.isin(L, np.flatnonzero(t > t.max() * .01))
sd = nd.distance_transform_edt(S) - nd.distance_transform_edt(~S); sd = nd.gaussian_filter(sd.astype(np.float32), 1.)
V, F, _, _ = marching_cubes(sd, .45); V = (V - 4) * h + lo
V, F = V.astype(np.float32), F[:, ::-1].astype(np.int64)
if len(F) > a.caras: V, F = fast_simplification.simplify(V, F, target_reduction=1 - a.caras / len(F), agg=4)
M = trimesh.Trimesh(V, F, process=True); trimesh.repair.fix_normals(M); 
if M.volume < 0: M.invert()
# --- UV y horneado
vm, F2, uv = xatlas.parametrize(M.vertices.astype(np.float32), M.faces.astype(np.uint32)); P, N = M.vertices[vm], M.vertex_normals[vm]
T = a.tex; pos = np.zeros((T, T, 3), np.float32); nor = np.zeros_like(pos); hay = np.zeros((T, T), bool)
for f in F2:
    q2 = uv[f] * T - .5; x0, y0 = np.maximum(np.floor(q2.min(0) - 1), 0).astype(int); x1, y1 = np.minimum(np.ceil(q2.max(0) + 1), T - 1).astype(int)
    if x1 < x0 or y1 < y0: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); A, B, Cc = q2; det = (B[0]-A[0])*(Cc[1]-A[1]) - (Cc[0]-A[0])*(B[1]-A[1])
    if abs(det) < 1e-9: continue
    b = ((gx-A[0])*(Cc[1]-A[1]) - (Cc[0]-A[0])*(gy-A[1])) / det; c = ((B[0]-A[0])*(gy-A[1]) - (gx-A[0])*(B[1]-A[1])) / det; al = 1 - b - c
    m = (al > -.02) & (b > -.02) & (c > -.02); 
    if m.any(): W = np.stack([al[m], b[m], c[m]], 1); pos[gy[m], gx[m]] = W @ P[f]; nor[gy[m], gx[m]] = W @ N[f]; hay[gy[m], gx[m]] = True
Q, Nq = pos[hay], nor[hay]; fuerte = op > .3; arb = cKDTree(X[fuerte]); Cf, of, Xf = C[fuerte], op[fuerte], X[fuerte]
d, i = arb.query(Q + Nq * h * .5, k=12, workers=-1); s = np.maximum(d[:, 2:3], h * .3); fuera = np.einsum("nkj,nj->nk", Xf[i] - Q[:, None], Nq) / h
w = np.exp(-.5 * (d / s) ** 2) * of[i] * np.exp(np.clip(fuera, -3, 1.5) * .8) + 1e-9; col = (Cf[i] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
img = np.zeros((T, T, 3), np.float32); img[hay] = col; _, (iy, ix) = nd.distance_transform_edt(~hay, return_indices=True); img = img[iy, ix]
im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
r = np.radians(a.giro - 90); G = np.array([[np.cos(r), 0, np.sin(r)], [0, 1, 0], [-np.sin(r), 0, np.cos(r)]]); P, N = P @ G.T, N @ G.T
P = P - [(P[:, 0].min() + P[:, 0].max()) / 2, P[:, 1].min(), (P[:, 2].min() + P[:, 2].max()) / 2]
if a.espejo: P[:, 0] *= -1; N[:, 0] *= -1; F2 = F2[:, ::-1]
if a.alto: P *= a.alto / P[:, 1].max()
mat = trimesh.visual.material.PBRMaterial(baseColorTexture=im, metallicFactor=a.metal, roughnessFactor=a.rugosidad)
uv2 = uv.copy(); uv2[:, 1] = 1 - uv2[:, 1]        # trimesh invierte V al exportar
trimesh.Trimesh(P, F2.astype(np.int64), vertex_normals=N, visual=trimesh.visual.TextureVisuals(uv=uv2, material=mat), process=False).export(a.glb)
print("ok", a.glb, "caras", len(F2), "medidas", np.round(np.ptp(P, 0), 3), "piezas", n, "estanca", M.is_watertight)
