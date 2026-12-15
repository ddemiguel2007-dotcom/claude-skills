---
name: chatterbox-tts
description: Natural offline text-to-speech and voice cloning with Resemble AI's Chatterbox (MIT), including Chatterbox Multilingual (23 languages, Spanish among them): install it in a Python 3.11 venv, download the weights from Hugging Face, clone a voice from a ~10 s reference WAV, control emotion with exaggeration/cfg_weight, generate long narration sentence by sentence, verify each line with Whisper and retry, and run it on CPU. Use when the user wants realistic voices, narration, dialogue, audiobooks, game or app voice-overs, dubbing, or voice cloning, or mentions Chatterbox; prefer it to Kokoro/Piper when naturalness and emotion matter more than speed.
---

# Chatterbox TTS

Repo: https://github.com/resemble-ai/chatterbox (package `chatterbox-tts`, MIT). Check the README there for the current model list: English `ChatterboxTTS`, `ChatterboxMultilingualTTS` (ar da de el en es fi fr he hi it ja ko ms nl no pl pt ru sv sw tr zh), and newer "Turbo" variants.

## Install (tested: chatterbox-tts 0.1.7, CPU, Linux)

```bash
uv venv -p 3.11 .venv && VIRTUAL_ENV=$PWD/.venv uv pip install chatterbox-tts "setuptools<81"
```
- `setuptools<81` is required: the Perth watermarker imports `pkg_resources`; without it `perth.PerthImplicitWatermarker` is `None` and loading fails with `TypeError: 'NoneType' object is not callable`.
- It pins numpy 1.26: install other libs with compatible versions (e.g. `pyarrow<17`).
- Weights (~3 GB for multilingual) come from the HF repo `ResembleAI/chatterbox`. In a sandbox with a proxy allowlist the downloads also need `cas-server.xethub.hf.co`, `cas-bridge.xethub.hf.co`, `us.aws.cdn.hf.co` (Xet storage) besides `huggingface.co`.

## Generate

```python
import torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(4)
m = ChatterboxMultilingualTTS.from_pretrained("cpu")          # "cuda" / "mps" if present
w = m.generate("Jueves, trece de marzo.", language_id="es",
               audio_prompt_path="ref.wav",                   # voice to clone; omit = default voice
               exaggeration=0.5, cfg_weight=0.5, temperature=0.8)
ta.save("out.wav", w, m.sr)                                    # m.sr == 24000, w shape (1, n)
```
English-only model: `from chatterbox.tts import ChatterboxTTS` and `generate(text, audio_prompt_path=...)`.

Knobs:
- `exaggeration` 0.25–2: emotion/intensity. 0.35 calm operator, 0.45 narrator, 0.7–0.9 distressed character.
- `cfg_weight` 0–1: lower = slower, more deliberate delivery (0.3 for dramatic, 0.5 default). With a reference voice whose language differs from the target, use `cfg_weight=0` to avoid accent transfer.
- `temperature` 0.7 gives steadier takes. Set `torch.manual_seed` per take for reproducibility.

Speed on 4 CPU cores: about 4–5× real time (8 s of speech ≈ 35 s).

## Reference voices
- 8–12 s of clean, single-speaker speech, mono, no music. Same language as the output gives the best accent.
- Public-domain sources: Multilingual LibriSpeech (LibriVox readers, CC BY 4.0) on HF `facebook/multilingual_librispeech`, e.g. `spanish/1_hours-00000-of-00001.parquet` (15 MB; columns `audio.bytes`, `speaker_id`, `transcript`). Pick speakers by median pitch with `librosa.pyin` (≈80–130 Hz male, 190–240 Hz female) and concatenate ~11 s per speaker.
- Never clone a real, identifiable person's voice without their consent; credit the dataset.

## Robust long-form pipeline
1. Split text into sentences (`re.split(r"(?<=[.?!])\s+", text)`). Long paragraphs in one call can skip or repeat words.
2. Generate each sentence, trim leading/trailing silence, join with ~0.3 s pauses.
3. Check each take with faster-whisper (`scripts/asr_check.py`, or inline `WhisperModel("small", compute_type="int8")`). Compare word sequences with `difflib.SequenceMatcher` after lowercasing, stripping accents and converting digits to words (`num2words(n, lang="es")`). Retry with another seed below ~0.9 and keep the best take.
4. Cache takes by hash of (voice settings, text) so re-runs only regenerate changed lines.
5. Keep subtitle cues from the real lengths of the generated clips.

Output carries Resemble's inaudible Perth watermark; mention it in credits.
