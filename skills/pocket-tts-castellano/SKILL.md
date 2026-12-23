---
name: pocket-tts-castellano
description: Natural offline text-to-speech in Spanish from Spain (castellano, with real z/c distinction) using Kyutai's Pocket TTS and the inferencekey Castilian fine-tune (CC BY 4.0), on CPU. Covers install, picking reference voices from Spain, generating takes, rejecting takes that skip words with Whisper, checking the accent with a phoneme recognizer, and adding distress with WORLD. Use when the user wants Spanish voices that sound like Spain, narration, dialogue, dubbing or game voice-overs in Spanish; prefer it to Chatterbox or Qwen3-TTS VoiceDesign for Castilian, whose accent this user rejected.
---

# Pocket TTS en castellano de España

- Library: https://github.com/kyutai-labs/pocket-tts (`pocket-tts`).
- Weights: https://huggingface.co/inferencekey/pocket-tts-spanish-24l-castilian (CC BY 4.0, 1.34 GB). Credit Kyutai and inferencekey.
- Usage terms forbid cloning or impersonating a voice without the speaker's explicit, lawful consent, and passing the audio off as a real recording. Never clone identifiable people without permission.

## Install (tested: pocket-tts 4.0.1, CPU, Linux)

```bash
uv venv -p 3.11 .venv && VIRTUAL_ENV=$PWD/.venv uv pip install pocket-tts soundfile "tokenizers<0.23"
```
`tokenizers` 1.0 breaks loading (`'Tokenizer' object has no attribute 'get_vocab_size'`), hence the pin.

## Generate

```python
import torch, soundfile as sf
from pocket_tts import TTSModel
m = TTSModel.load_model(config="hf://inferencekey/pocket-tts-spanish-24l-castilian/config.yaml", temp=0.7)
voice = m.get_state_for_audio_prompt("lector.wav")   # clean 5-10 s clip of a speaker FROM SPAIN
torch.manual_seed(1)
wav = m.generate_audio(voice, "Diez cocineros cocinan cien cebollas en Zaragoza.")
sf.write("out.wav", wav.float().cpu().numpy().reshape(-1), m.sample_rate)   # 24 kHz
```
About 1.3 s of CPU time per second of audio with 2 threads.

## What makes it good

1. **Reference decides the accent and mood.** A calm reader gives a calm voice; for shouting or crying, use a consented recording of someone doing it.
2. **One sentence at a time**, joined with ~0.3 s of silence. In texts with many short sentences the model sometimes skips the last ones.
3. **Verify every take**: transcribe with faster-whisper `medium` (`small` mishears), compare words, retry with another seed. Proper names are misspelled by Whisper: normalise them before comparing, or good takes get rejected.
4. **Avoid monotony**: among correct takes keep the one with the largest F0 standard deviation in semitones.
5. **Write out numbers and times**; replace "..." with a comma or a full stop.
6. **Check the accent**: `facebook/wav2vec2-xlsr-53-espeak-cv-ft` outputs `θ` for z/ce/ci. Correct Whisper text does not prove a good accent: the takes this user rejected transcribed well but had no `θ`.
7. **Distress** (e.g. an emergency call): with `pyworld`, raise F0 about 3.5 semitones, widen it x1.35, add a ~6 Hz tremor and lift 1.5-3.5 kHz by 6-8 dB, then apply the 300-3400 Hz phone band, which hides artefacts. Re-verify afterwards.

Public-domain readers from Spain: `Blakus/Spanish_spain_dataset_100h` on Hugging Face (LibriVox, 16 kHz, no speaker IDs: cluster with `resemblyzer`, and check `θ`, since some readers are not from Spain). Public domain is not the same as consent to cloning: tell the user before publishing.
