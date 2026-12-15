"""Transcribe WAV files with faster-whisper to check that TTS output says the right thing.
Usage: python asr_check.py <lang> file1.wav file2.wav ..."""
import sys
from faster_whisper import WhisperModel
lang, files = sys.argv[1], sys.argv[2:]
m = WhisperModel("small", device="cpu", compute_type="int8")
for f in files:
    segs, _ = m.transcribe(f, language=lang)
    print(f, "->", " ".join(s.text.strip() for s in segs), flush=True)
