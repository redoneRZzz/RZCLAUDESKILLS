"""Original instrumental background music for Reels (synthesized, no samples, no copyright issues).

Usage: python make_music.py <out.wav> <seconds> <variant 0-2>
Each variant has its own key, chords, tempo and pattern, so Reels don't share the same track.
"""
import sys, wave
import numpy as np

SR = 44100
out, secs, variant = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])

VARIANTS = [
    # (bpm, chord roots in semitones from A3, chord quality list, arp pattern)
    dict(bpm=88, base=57, chords=[(0, "m"), (-4, "M"), (3, "M"), (-2, "M")], arp=[0, 1, 2, 1, 3, 2, 1, 2]),   # Am F C G
    dict(bpm=80, base=50, chords=[(0, "M"), (7, "M"), (9, "m"), (5, "M")], arp=[0, 2, 1, 3, 0, 2, 1, 2]),    # D A Bm G
    dict(bpm=94, base=52, chords=[(0, "m"), (8, "M"), (3, "M"), (10, "M")], arp=[0, 1, 2, 3, 2, 1, 0, 1]),   # Em C G D
]
v = VARIANTS[variant % 3]
beat = 60.0 / v["bpm"]
bar = 4 * beat
n = int(secs * SR)
t_all = np.arange(n) / SR
mix = np.zeros(n)

def hz(midi): return 440.0 * 2 ** ((midi - 69) / 12)

def chord_notes(root, q):
    third = 3 if q == "m" else 4
    return [root, root + third, root + 7, root + 12]

def add(sig, start):
    i = int(start * SR)
    if i >= n: return
    j = min(n, i + len(sig))
    mix[i:j] += sig[: j - i]

# Pads: additive tones with slow attack/release, one chord per bar
for b in range(int(np.ceil(secs / bar)) + 1):
    root, q = v["chords"][b % 4]
    dur = bar * 1.15
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.9).clip(0)
    sig = np.zeros_like(t)
    for note in chord_notes(v["base"] + root, q)[:3]:
        f = hz(note)
        for h, a in [(1, 1.0), (2, 0.35), (3, 0.12)]:
            sig += a * np.sin(2 * np.pi * f * h * t + 0.3 * np.sin(2 * np.pi * 0.25 * t))
    add(0.045 * env * sig, b * bar)
    # bass on the root, one octave down
    f = hz(v["base"] + root - 12)
    tb = np.arange(int(bar * SR)) / SR
    benv = np.exp(-tb * 1.2) * np.minimum(1, tb / 0.02)
    add(0.16 * benv * (np.sin(2 * np.pi * f * tb) + 0.2 * np.sin(4 * np.pi * f * tb)), b * bar)

# Arpeggio: soft plucks on eighth notes, starts after 2 bars
step = beat / 2
k = 0
while k * step < secs:
    b = int(k * step // bar)
    if b >= 2:
        root, q = v["chords"][b % 4]
        notes = chord_notes(v["base"] + root + 12, q)
        f = hz(notes[v["arp"][k % 8]])
        t = np.arange(int(0.6 * SR)) / SR
        env = np.exp(-t * 6) * np.minimum(1, t / 0.004)
        add(0.05 * env * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)), k * step)
    k += 1

# Drums: kick on beats 1 and 3, closed hat on off-beats, from bar 1
rng = np.random.default_rng(7 + variant)
k = 0
while k * beat < secs:
    if k >= 4:
        if k % 2 == 0:
            t = np.arange(int(0.35 * SR)) / SR
            f = 50 + 70 * np.exp(-t * 30)
            add(0.30 * np.exp(-t * 9) * np.sin(2 * np.pi * np.cumsum(f) / SR), k * beat)
        t = np.arange(int(0.05 * SR)) / SR
        noise = np.diff(rng.standard_normal(len(t) + 1))
        add(0.018 * np.exp(-t * 80) * noise, k * beat + beat / 2)
    k += 1

# Simple echo for space, then fades and normalization
d = int(beat * 0.75 * SR)
echo = np.zeros(n); echo[d:] = mix[:-d] * 0.25
mix = mix + echo
fade_in, fade_out = int(1.0 * SR), int(2.5 * SR)
mix[:fade_in] *= np.linspace(0, 1, fade_in)
mix[-fade_out:] *= np.linspace(1, 0, fade_out)
mix = np.tanh(mix * 1.2)
mix *= 0.5 / np.max(np.abs(mix))  # peak about -6 dBFS: background level under no voice

stereo = np.stack([mix, np.roll(mix, int(0.012 * SR)) * 0.95], axis=1)
pcm = (stereo * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote", out, f"{secs:.1f}s variant {variant} bpm {v['bpm']}")
