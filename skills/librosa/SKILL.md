---
name: librosa
description: Analyze music and audio in Python with librosa: load audio, detect tempo, beats and onsets for beat-synced video edits, compute spectrograms, mel spectrograms, MFCC and chroma features, pitch tracking (pyin), harmonic/percussive separation, time stretching and pitch shifting, segment structure, and plot waveforms or spectrograms. Use when the user wants beat or cut timestamps from a song, to sync animation or video cuts to music, audio features for ML, BPM or key estimation, or any audio analysis in Python; also when a video skill (video-shotcraft, lemo-opuscar, manim) needs music timing.
---

# librosa

Python library for music/audio analysis. `pip install librosa soundfile` (ffmpeg on PATH helps load mp3/m4a through audioread). Docs: https://librosa.org/doc/latest/ ; examples gallery there. For exact signatures check `help(librosa.x)` or the source: keyword-only arguments are enforced (`librosa.load(path, sr=None)`, `beat_track(y=y, sr=sr)`), positional calls fail in recent versions.

## Core recipes

```python
import librosa, numpy as np, soundfile as sf

y, sr = librosa.load("song.mp3", sr=None, mono=True)  # sr=None keeps the native rate; default resamples to 22050
dur = librosa.get_duration(y=y, sr=sr)

# Tempo + beats (beat-synced cuts)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")   # tempo may be a 1-element array: float(np.atleast_1d(tempo)[0])
downbeats_guess = beats[::4]                                        # librosa has no downbeat tracker; every 4th beat is a heuristic

# Onsets (hits, accents) for cut points
onset_env = librosa.onset.onset_strength(y=y, sr=sr)
onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, units="time", backtrack=True)

# Loudness / energy curve (where the drop is)
rms = librosa.feature.rms(y=y)[0]; times = librosa.times_like(rms, sr=sr)

# Harmonic / percussive split (beats from drums only are cleaner)
y_h, y_p = librosa.effects.hpss(y)

# Features
S_db = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)
mel = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128), ref=np.max)
mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
chroma = librosa.feature.chroma_cqt(y=y, sr=sr)                  # key estimation: correlate mean chroma with key profiles

# Pitch
f0, voiced, prob = librosa.pyin(y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C7"), sr=sr)

# Edit and save (librosa.output was removed: write with soundfile)
sf.write("faster.wav", librosa.effects.time_stretch(y, rate=1.1), sr)
sf.write("up2.wav", librosa.effects.pitch_shift(y, sr=sr, n_steps=2), sr)
```

Frames ↔ time: `librosa.frames_to_time(frames, sr=sr, hop_length=512)` (default hop 512). Keep `hop_length` consistent across calls.

Structure / sections: `librosa.segment.recurrence_matrix` + `librosa.segment.agglomerative(features, k)` on beat-synchronous chroma/MFCC (`librosa.util.sync`) to find verse/chorus boundaries.

Plots: `import librosa.display, matplotlib.pyplot as plt; librosa.display.specshow(S_db, sr=sr, x_axis="time", y_axis="log")`; `librosa.display.waveshow(y, sr=sr)`.

## For video sync

Export a JSON of timestamps (beats, onsets above a strength percentile, section boundaries, RMS peaks) and drive cuts/animations from it; convert to frames with `round(t * fps)`. Check the result by listening/looking: beat trackers can lock to half or double tempo (pass `start_bpm=` or `tightness=` to steer).
