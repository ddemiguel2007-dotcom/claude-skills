---
name: qwen3-tts
description: Offline text-to-speech with Alibaba's Qwen3-TTS (Apache 2.0, `qwen-tts` package, 10 languages): design a voice from a written description, clone a voice from a short clip, or use 9 preset speakers with style instructions, then keep one consistent voice across many lines. Covers install, CPU use, seeds and takes, and checking the output. Use when the user mentions Qwen3-TTS or Qwen TTS, wants to invent a voice by describing it, or wants a free local alternative to Chatterbox or ElevenLabs. Read the Spanish section before choosing it for Spanish from Spain.
---

# Qwen3-TTS

Repo: https://github.com/QwenLM/Qwen3-TTS (Apache 2.0). Languages: Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian.

## Spanish from Spain: read first

VoiceDesign samples that asked for a marked Madrid accent (best of 3 takes each) were rejected on listening in December 2026: hard to understand, and they sounded like English speakers. Whisper had transcribed similar samples correctly, so a good transcription does not show that the accent is good.

- Do not offer VoiceDesign as the solution for peninsular Spanish. None of the 9 preset speakers is a native Spanish speaker either.
- Cloning a real recording of a speaker from Spain with the Base model is the remaining option. It has not been judged by ear yet: send one or two samples before generating a batch.

## Pick a model

All are `Qwen/Qwen3-TTS-12Hz-<name>` on Hugging Face.

| Name | Method | Use |
|---|---|---|
| 1.7B-VoiceDesign | `generate_voice_design(text, language, instruct)` | Voice from a description |
| 1.7B-Base, 0.6B-Base | `generate_voice_clone(text, language, ref_audio, ref_text)` | Clone a clip (3 s or more); no `instruct` |
| 1.7B-CustomVoice | `generate_custom_voice(text, language, speaker, instruct)` | Preset speakers with style control |
| 0.6B-CustomVoice | same, without `instruct` | Preset speakers, smaller |

Presets: Vivian, Serena, Uncle_Fu, Dylan, Eric (Chinese), Ryan, Aiden (English), Ono_Anna (Japanese), Sohee (Korean). Each sounds best in its native language.

## Install

```bash
uv venv -p 3.11 .venv && VIRTUAL_ENV=$PWD/.venv uv pip install qwen-tts
```

- Use a separate venv: it pins `transformers==4.57.3` and `accelerate==1.12.0`. On Linux the venv takes about 6.4 GB, because PyPI's torch includes CUDA.
- The two 1.7B models (VoiceDesign and Base) take about 8.5 GB together.
- Warnings about `flash-attn` and `sox` are harmless on CPU. On a GPU, install `flash-attn` and pass `attn_implementation="flash_attention_2"` with `dtype=torch.bfloat16`.
- Behind a proxy allowlist, the weights need `huggingface.co` and its Xet storage hosts (`cas-server.xethub.hf.co`, `cas-bridge.xethub.hf.co`, `us.aws.cdn.hf.co`).

## One voice, many lines

VoiceDesign gives a different voice on each call. For a character or narrator, make one reference clip and clone it for every line. `scripts/voice_lines.py` does both steps, on GPU if there is one and otherwise on CPU:

```bash
# 1. Reference voice; also writes ref.txt with the transcript
.venv/bin/python scripts/voice_lines.py design --language English \
  --instruct "Man, about 45, low calm narrator voice" --text "Nobody heard a thing that night." --out ref.wav
# 2. Every line in lines.json ({"id": "text"}) with that voice, 3 takes each
.venv/bin/python scripts/voice_lines.py clone --language English \
  --ref ref.wav --ref-text-file ref.txt --lines lines.json --outdir out --seeds 11 23 37
```

With a real recording, skip step 1 and write its exact transcript in `ref.txt`. The clone follows the delivery of the reference, so record or design one clip per emotion (calm, crying, shouting). `x_vector_only_mode=True` works without a transcript, with lower quality.

## Getting good takes

- Describe age, gender, pitch, pace, emotion and situation in `instruct`. Set `language` explicitly.
- Output is random: fix `torch.manual_seed` and compare several takes.
- Set `max_new_tokens`. The default allows 2048 tokens, close to 3 minutes of audio at 12.5 tokens per second, so a runaway take is very slow on CPU.
- Check the words with faster-whisper, using `asr_check.py` from the `chatterbox-tts` skill. Then let the user listen: Whisper does not measure accent or naturalness.
- Expect about 6 to 7 seconds of work per second of audio on 4 CPU cores, plus loading the model.

## Consent

Never clone a real, identifiable person without their permission. For open recordings, follow the dataset's licence and credit it.

## More

- Streaming, batch lists and tokenizer use: repo README and `examples/`.
- Fine-tuning a single speaker on Base: `finetuning/README.md` (its examples use a CUDA GPU).
- Web demo: `qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --port 8000`.
