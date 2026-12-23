"""Qué sonido se oye en cada instante de cada grabación, para mover los labios.
Uso: visemas.py <modelo CTC de fonemas (wav2vec2 IPA)> <carpeta voz>   ->  escribe visemas.json { clave: "PP12 AA18 ..." } (centésimas de segundo)
Solo procesa las grabaciones nuevas o cambiadas."""
import json, os, re, sys, glob, torch, librosa, numpy as np
from transformers import Wav2Vec2ForCTC
torch.set_num_threads(2)
MOD, DIR = sys.argv[1:3]
V = json.load(open(f"{MOD}/vocab.json")); I = {v: k for k, v in V.items()}
M = Wav2Vec2ForCTC.from_pretrained(MOD).eval()
def vis(p):
    p = re.sub(r"[ːˈˌ̪̩̃.]", "", p)
    if not p or p[0] in "<[|": return None
    c = p[0]
    for v, s in (("PP", "pbmβ"), ("FF", "fvʋɱ"), ("TH", "θðT"), ("DD", "tdɗʈɖ"), ("KK", "kgɡɣxhχqɢʔħ"), ("CH", "ʃʒ"), ("SS", "szɕʑʂʐ"),
                 ("NN", "nlɲŋʎɫɭɳ"), ("RR", "rɾɹʁɻɽ"), ("AA", "aɐɑäæʌ"), ("EE", "eɛəɜœø"), ("II", "iɪyjʝɨʏ"), ("OO", "oɔɒɵ"), ("UU", "uʊwʉɯ")):
        if c in s: return "CH" if p[:2] in ("tʃ", "dʒ", "tɕ") else v
    return None
def pista(f):
    y, _ = librosa.load(f, sr=16000); x = (y - y.mean()) / (y.std() + 1e-7)
    with torch.no_grad(): L = M(torch.tensor(x, dtype=torch.float32)[None]).logits[0]
    ids = L.argmax(-1).tolist(); dt = len(y) / 16000 / len(ids)
    e = librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0]; um = np.percentile(e, 95) * .06
    ev = []; q = None
    for i, k in enumerate(ids):
        if k != q and (v := vis(I[k])): ev.append([v, i * dt])
        q = k
    out = []; fin = len(y) / 16000
    for j, (v, t) in enumerate(ev):
        out.append((v, t)); sig = ev[j + 1][1] if j + 1 < len(ev) else fin
        if sig - t > .16:  # ¿hay una pausa de verdad antes del siguiente sonido?
            a, b = int((t + .05) * 100), int(sig * 100); s = [i for i in range(a, min(b, len(e))) if e[i] < um]
            if len(s) > 7: out.append(("__", s[0] / 100))
    out.append(("__", min(fin, (ev[-1][1] if ev else 0) + .25))) if not out or out[-1][0] != "__" else None
    return " ".join(f"{v}{round(t * 100)}" for v, t in out)
SAL = f"{DIR}/visemas.json"; R = json.load(open(SAL)) if os.path.exists(SAL) else {}
for f in sorted(glob.glob(f"{DIR}/*.mp3")):
    k = os.path.basename(f)[:-4]
    if k in R and os.path.getmtime(f) < os.path.getmtime(SAL): continue
    R[k] = pista(f)
R = {k: v for k, v in sorted(R.items()) if os.path.exists(f"{DIR}/{k}.mp3")}
json.dump(R, open(SAL, "w"), indent=0); print("FINVIS", len(R))
