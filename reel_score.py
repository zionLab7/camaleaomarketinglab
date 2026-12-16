"""Original instrumental cues and transition effects, synthesized locally."""

import wave
import numpy as np

S = 24000


def fade(t, d):
    return np.clip(t / 0.014, 0, 1) * np.clip((d - t) / 0.095, 0, 1)


def score(scenes, n, variant):
    rng = np.random.default_rng(19 + variant)
    out = np.zeros(n)
    beat = 60 / [88, 96, 104][variant]

    def add(pos, d, f, g, tone):
        i = round(pos * S)
        t = np.arange(min(round(d * S), n - i)) / S
        p = 2 * np.pi * f * t
        if tone == "keys":
            x = np.sin(p + 0.72 * np.sin(2 * p) * np.exp(-6 * t)) + 0.19 * np.sin(
                2.002 * p
            )
            x *= np.exp(-[2, 3, 5][variant] * t)
        elif tone == "bass":
            x = np.sin(p) * np.exp(-3 * t)
        elif tone == "air":
            x = np.diff(rng.normal(size=len(t) + 1)) * np.sin(np.pi * t / d) ** 2
        else:
            x = np.sin(p + 9 * (1 - np.exp(-32 * t))) * np.exp(-22 * t)
        out[i : i + len(t)] += g * x * fade(t, d)

    chords = [
        (41, 57, 60, 64, 67),
        (40, 55, 59, 62, 67),
        (38, 53, 57, 60, 64),
        (43, 53, 57, 59, 62),
    ]
    hz = lambda m: 440 * 2 ** ((m - 69 + variant * 2) / 12)
    for i, start in enumerate(np.arange(0, n / S, 4 * beat)):
        root, *notes = chords[(i + variant) % 4]
        for off in ([0, 1.5, 3], [0, 2.5], [0, 0.75, 2, 3.5])[variant]:
            for k, m in enumerate(notes):
                add(start + off * beat + k * 0.016, 1.45, hz(m), 0.085, "keys")
        for off in (0, 2):
            add(start + off * beat, 1, hz(root), 0.19, "bass")
            add(start + off * beat, 0.22, 51, 0.16, "kick")
            add(start + (off + 0.5) * beat, 0.095, 0, 0.014, "air")
        for k, m in enumerate((notes[i % 3], notes[3])):
            add(start + (1 + k * 0.5) * beat, 0.78, hz(m + 12), 0.074, "keys")
    for i, scene in enumerate(scenes[1:]):
        at = scene["start"]
        add(at - 0.18, 0.29, 0, 0.018, "air")
        add(at, 0.55, hz(72 + variant), 0.085, "keys")
        if i == len(scenes) - 2:
            add(at + 0.12, 0.82, hz(76 + variant), 0.085, "keys")
    t = np.arange(n) / S
    return out * fade(t, n / S) * np.clip((n / S - t) / 1.15, 0, 1)


def compose(scenes, seconds, variant, work):
    audio = score(scenes, int(seconds * S), variant)
    path = work / "score.wav"
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, S, 0, "NONE", ""))
        out.writeframes((audio.clip(-1, 1) * 32767).astype("<i2").tobytes())
    return path
