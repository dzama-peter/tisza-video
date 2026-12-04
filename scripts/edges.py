"""Snap rough cut points to real silence. Whisper word times are often 0.3-1 s early at a word's end.

usage: python edges.py audio.wav START END [START END ...]
  audio.wav: mono 16-bit WAV of the source (ffmpeg -i src.mp4 -ac 1 -ar 16000 audio.wav)
  START/END: whisper times (s) of the first word's start and the last word's end
prints: snapped_start snapped_end per pair. Check each by ear/RMS before rendering.
"""
import sys, wave
import numpy as np


def rms_db(path):
    wf = wave.open(path)
    hop = wf.getframerate() // 100  # 10 ms
    a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    a = a[: len(a) // hop * hop].reshape(-1, hop)
    return 20 * np.log10(np.sqrt((a ** 2).mean(axis=1)) + 1e-9)


def quiet_edge(r, t, direction, limit, floor=-45.0, need=0.15):
    """First moment from t (forward for an end, backward for a start) where audio stays below floor for `need` s."""
    i, n, step = int(t * 100), int(need * 100), 1 if direction > 0 else -1
    for k in range(int(limit * 100)):
        j = i + step * k
        run = r[j:j + n] if step > 0 else r[max(0, j - n + 1):j + 1]
        if len(run) == n and (run < floor).all():
            return j / 100
    return None


def snap(r, a, b):
    qa = quiet_edge(r, a, -1, limit=0.6)
    qb = quiet_edge(r, b, +1, limit=1.5)
    # no silence found = speech runs on; fall back to generous padding rather than clipping the word
    return (round(qa - 0.04, 2) if qa is not None else round(a - 0.12, 2),
            round(qb + 0.25, 2) if qb is not None else round(b + 0.5, 2))


if __name__ == "__main__":
    r = rms_db(sys.argv[1])
    v = list(map(float, sys.argv[2:]))
    for a, b in zip(v[::2], v[1::2]):
        print(*snap(r, a, b))
