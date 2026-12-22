#!/usr/bin/env python3
"""Generate voice lines with Qwen3-TTS, one consistent voice for all of them.

Step 1, make a reference voice (skip it if you have a real recording and its transcript):
  voice_lines.py design --instruct "Mujer de 40 años, voz grave..." --text "..." --language Spanish --out ref.wav
Step 2, speak every line with that voice (ref.txt holds the reference transcript):
  voice_lines.py clone --ref ref.wav --ref-text-file ref.txt --lines lines.json --language Spanish --outdir out

lines.json: {"line-id": "text", ...}. Existing out/<id>-s<seed>.wav files are skipped, so a rerun resumes.
"""
import argparse, json, os, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


def load(name):
    if torch.cuda.is_available():
        return Qwen3TTSModel.from_pretrained(name, device_map="cuda:0", dtype=torch.bfloat16)
    torch.set_num_threads(os.cpu_count() or 4)
    return Qwen3TTSModel.from_pretrained(name, device_map="cpu", dtype=torch.float32)


def save(path, wav, sr, t0):
    sf.write(path, wav, sr)
    print(f"ok {path} audio={len(wav) / sr:.1f}s took={time.time() - t0:.0f}s", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("design")
    d.add_argument("--instruct", required=True)
    d.add_argument("--text", required=True)
    d.add_argument("--out", required=True, help="a .txt with the transcript is written next to it")
    d.add_argument("--model", default="Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign")
    c = sub.add_parser("clone")
    c.add_argument("--ref", required=True)
    c.add_argument("--ref-text-file", required=True)
    c.add_argument("--lines", required=True)
    c.add_argument("--outdir", required=True)
    c.add_argument("--model", default="Qwen/Qwen3-TTS-12Hz-1.7B-Base")
    for s in (d, c):
        s.add_argument("--language", default="Spanish")
        s.add_argument("--seeds", type=int, nargs="+", default=[11])
        s.add_argument("--max-new-tokens", type=int, default=600, help="12.5 tokens = 1 s of audio; stops runaway takes")
    a = p.parse_args()

    if a.cmd == "design":
        model = load(a.model)
        stem, ext = os.path.splitext(a.out)
        for seed in a.seeds:
            path = a.out if len(a.seeds) == 1 else f"{stem}-s{seed}{ext}"
            torch.manual_seed(seed)
            t0 = time.time()
            wavs, sr = model.generate_voice_design(text=a.text, language=a.language, instruct=a.instruct,
                                                   max_new_tokens=a.max_new_tokens)
            save(path, wavs[0], sr, t0)
        with open(stem + ".txt", "w", encoding="utf-8") as f:
            f.write(a.text)
        return

    with open(a.lines, encoding="utf-8") as f:
        lines = json.load(f)
    with open(a.ref_text_file, encoding="utf-8") as f:
        ref_text = f.read().strip()
    os.makedirs(a.outdir, exist_ok=True)
    todo = [(k, t, s, os.path.join(a.outdir, f"{k}-s{s}.wav")) for k, t in lines.items() for s in a.seeds]
    todo = [x for x in todo if not os.path.exists(x[3])]
    if not todo:
        print("nothing to do")
        return
    model = load(a.model)
    prompt = model.create_voice_clone_prompt(ref_audio=a.ref, ref_text=ref_text)
    for _, text, seed, path in todo:
        torch.manual_seed(seed)
        t0 = time.time()
        wavs, sr = model.generate_voice_clone(text=text, language=a.language, voice_clone_prompt=prompt,
                                              max_new_tokens=a.max_new_tokens)
        save(path, wavs[0], sr, t0)


if __name__ == "__main__":
    main()
