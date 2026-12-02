"""Ambient sci-fi documentary synthesizer for the 36s 3D Quantum Interpretations video.

Generates `video_3d/output/ambient_score.wav` (36.0s, 44100 Hz, stereo 16-bit PCM)
using pure Python stdlib (`wave`, `math`, `pathlib`) + `numpy`.
"""

from __future__ import annotations

import math
from pathlib import Path
import wave

import numpy as np

SAMPLE_RATE = 44100
DURATION_SEC = 36.0
CHAPTER_SEC = 6.0

# 6 cosmic documentary pad chords (Hz): warm minor9 / maj9 / sus2 / add9 voicings
CHAPTER_CHORDS: list[list[float]] = [
    [73.42, 146.83, 220.00, 261.63, 329.63],   # Ch0 (0-6s): Dm9 (intro / superposition)
    [87.31, 174.61, 261.63, 329.63, 392.00],   # Ch1 (6-12s): Fmaj9 (Born rule / branching)
    [65.41, 130.81, 196.00, 293.66, 392.00],   # Ch2 (12-18s): Csus2 (quantum Darwinism)
    [55.00, 110.00, 164.81, 246.94, 329.63],   # Ch3 (18-24s): Am9 (Wigner's friend / QBism)
    [58.27, 116.54, 174.61, 261.63, 349.23],   # Ch4 (24-30s): Bbmaj9 (double-slit & eraser)
    [73.42, 146.83, 220.00, 293.66, 440.00],   # Ch5 (30-36s): D5/Dsus2 (Bell / Tsirelson)
]

CHIME_FREQS: list[float] = [587.33, 659.25, 783.99, 880.00, 1046.50, 1174.66]


def _smooth_window(t: np.ndarray, start: float, end: float, fade: float = 1.4) -> np.ndarray:
    """Raised-cosine chapter envelope with smooth crossfades."""
    w = np.zeros_like(t)
    in_mask = (t >= start - fade) & (t < start)
    mid_mask = (t >= start) & (t <= end)
    out_mask = (t > end) & (t <= end + fade)

    if np.any(in_mask):
        w[in_mask] = 0.5 * (1.0 - np.cos(math.pi * (t[in_mask] - (start - fade)) / fade))
    w[mid_mask] = 1.0
    if np.any(out_mask):
        w[out_mask] = 0.5 * (1.0 + np.cos(math.pi * (t[out_mask] - end) / fade))
    return w


def synthesize_ambient_score(output_path: Path) -> Path:
    """Synthesize the 36.0s stereo ambient score and write it to `output_path`."""
    n_samples = int(round(SAMPLE_RATE * DURATION_SEC))
    t = np.linspace(0.0, DURATION_SEC, n_samples, endpoint=False, dtype=np.float64)

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # 1. Warm evolving cosmic pad chords across the 6 chapters
    lfo_slow = 0.85 + 0.15 * np.sin(2.0 * math.pi * 0.11 * t)
    lfo_shimmer = 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.17 * t + 1.1)

    for idx, freqs in enumerate(CHAPTER_CHORDS):
        start = idx * CHAPTER_SEC
        end = (idx + 1) * CHAPTER_SEC
        env = _smooth_window(t, start, end, fade=1.6)

        pad_l = np.zeros(n_samples, dtype=np.float64)
        pad_r = np.zeros(n_samples, dtype=np.float64)

        for voice_i, f0 in enumerate(freqs):
            weight = 1.0 / (1.0 + 0.35 * voice_i)
            detune_l = 1.0 - 0.0018 * (voice_i + 1) * 0.35
            detune_r = 1.0 + 0.0018 * (voice_i + 1) * 0.35

            # Fundamental + gentle warm 2nd harmonic
            v_l = np.sin(2.0 * math.pi * (f0 * detune_l) * t) + 0.18 * np.sin(
                2.0 * math.pi * (2.0 * f0 * detune_l) * t + 0.4
            )
            v_r = np.sin(2.0 * math.pi * (f0 * detune_r) * t + 0.3) + 0.18 * np.sin(
                2.0 * math.pi * (2.0 * f0 * detune_r) * t + 0.7
            )
            pad_l += weight * v_l
            pad_r += weight * v_r

        left += env * lfo_slow * pad_l * 0.22
        right += env * lfo_shimmer * pad_r * 0.22

    # 2. Gentle crystalline sine chimes at each 6s transition
    for idx, freq in enumerate(CHIME_FREQS):
        t0 = idx * CHAPTER_SEC + (0.08 if idx == 0 else 0.0)
        mask = t >= t0
        dt = t[mask] - t0
        attack = 1.0 - np.exp(-dt / 0.018)
        decay = np.exp(-dt / 2.1)
        chime_env = attack * decay

        chime = (
            0.70 * np.sin(2.0 * math.pi * freq * dt)
            + 0.22 * np.sin(2.0 * math.pi * (freq * 2.0) * dt) * np.exp(-dt / 0.9)
            + 0.08 * np.sin(2.0 * math.pi * (freq * 3.0) * dt) * np.exp(-dt / 0.45)
        )
        pan = 0.5 + 0.22 * math.sin(idx * 1.3)
        left[mask] += chime_env * chime * (1.0 - pan) * 0.36
        right[mask] += chime_env * chime * pan * 0.36

    # 3. Global fade-in (1.2s) and fade-out (2.2s)
    fade_in_n = int(1.2 * SAMPLE_RATE)
    fade_out_n = int(2.2 * SAMPLE_RATE)
    global_env = np.ones(n_samples, dtype=np.float64)
    global_env[:fade_in_n] = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, fade_in_n)))
    global_env[-fade_out_n:] = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, fade_out_n)))

    left *= global_env
    right *= global_env

    # 4. Smooth normalization to 85% of 16-bit signed range
    peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-9)
    scale = (0.85 * 32767.0) / peak
    stereo = np.empty((n_samples, 2), dtype=np.int16)
    stereo[:, 0] = np.clip(np.round(left * scale), -32768, 32767).astype(np.int16)
    stereo[:, 1] = np.clip(np.round(right * scale), -32768, 32767).astype(np.int16)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(stereo.tobytes())

    return output_path


def main() -> None:
    out_file = Path(__file__).resolve().parent / "output" / "ambient_score.wav"
    written = synthesize_ambient_score(out_file)
    size_kb = written.stat().st_size / 1024.0
    print(f"Generated {written} ({DURATION_SEC:.1f}s, {SAMPLE_RATE} Hz, stereo 16-bit, {size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
