"""Find cut points that keep whole words. Whisper word times are not cut points: a word often sounds on
after its whisper end, and whisper gives the next word's start as the same instant even when there is a pause.

Each end edge is therefore tested: the clip is transcribed as if cut at several points after the word, which
shows where the last word is heard whole and where the next word begins to be heard. The cut goes to the
quietest spot inside that window. This needs faster-whisper with large-v3 already downloaded (the model that
made the transcript); without it the finder falls back to loudness alone and marks the edge UNVERIFIED.

usage, from <job>/work/ (audio16k.wav, transcript.json, reels.json):
  python edges.py --check          report every end edge of reels.json
  python edges.py --check --write  also move the end edges (reels.json is backed up to reels.json.bak)
"""
import difflib, glob, json, os, re, shutil, site, sys, wave
import numpy as np

OFFSETS = (-0.04, 0.04, 0.12, 0.20, 0.28, 0.36, 0.45, 0.55, 0.70)  # trial cuts, s after the whisper word end
_model = None


def load_audio(path):
    wf = wave.open(path)
    if wf.getframerate() != 16000 or wf.getnchannels() != 1:
        raise SystemExit(f"{path}: need 16 kHz mono (ffmpeg -i src.mp4 -ac 1 -ar 16000 audio16k.wav)")
    return np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768


def rms_db(path):
    """Level per 10 ms of the speech band only: room rumble and hum would hide the pauses."""
    a = load_audio(path)
    spec = np.fft.rfft(a)
    f = np.fft.rfftfreq(len(a), 1 / 16000)
    spec[(f < 200) | (f > 4000)] = 0
    a = np.fft.irfft(spec, len(a)).astype(np.float32)
    a = a[: len(a) // 160 * 160].reshape(-1, 160)  # 10 ms
    return 20 * np.log10(np.sqrt((a ** 2).mean(axis=1)) + 1e-9)


def quiet_floor(r, t):
    """Silence threshold near t: rooms and halls are never digitally quiet, so it follows the local noise."""
    return np.percentile(r[max(0, int((t - 4) * 100)):int((t + 4) * 100)], 15) + 6


def quiet_edge(r, t, direction, limit, need=0.12):
    """First moment from t (forward for an end, backward for a start) where audio stays quiet for `need` s."""
    i, n, step, floor = int(t * 100), int(need * 100), 1 if direction > 0 else -1, quiet_floor(r, t)
    for k in range(int(limit * 100)):
        j = i + step * k
        run = r[j:j + n] if step > 0 else r[max(0, j - n + 1):j + 1]
        if len(run) == n and (run < floor).all():
            return j / 100
    return None


def model():
    """faster-whisper large-v3 if it can be loaded without downloading anything, else False."""
    global _model
    if _model is None:
        for sp in site.getsitepackages():
            for d in glob.glob(os.path.join(sp, "nvidia", "*", "bin")):
                os.add_dll_directory(d)
                os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
        _model = False
        try:
            from faster_whisper import WhisperModel
            for device, kind in (("cuda", "int8_float16"), ("cpu", "int8")):
                try:
                    _model = WhisperModel("large-v3", device=device, compute_type=kind, local_files_only=True)
                    break
                except Exception as e:
                    print(f"edges: large-v3 on {device} not loaded ({e})", file=sys.stderr)
        except ImportError:
            print("edges: faster-whisper is not installed in this Python: edges are not verified", file=sys.stderr)
    return _model


def norm(t):
    return re.sub(r"[^\w]", "", t.lower())


def heard(audio, word, cut, lang):
    """What a clip cut at `cut` ends with: 'whole' (the word), 'next' (something after it) or 'short'."""
    clip = np.concatenate([audio[max(0, int((cut - 2.5) * 16000)):int(cut * 16000)], np.zeros(8000, np.float32)])
    segs, _ = model().transcribe(clip, language=lang, beam_size=5, word_timestamps=True,
                                 condition_on_previous_text=False)
    ws = [w for s in segs for w in s.words if norm(w.word)]
    if not ws:
        return "short"
    want = norm(word)

    def same(w):
        got = norm(w.word)
        return (difflib.SequenceMatcher(None, got, want).ratio() >= 0.8 and got[-2:] == want[-2:]
                and w.probability >= 0.8)

    if same(ws[-1]):
        return "whole"
    return "next" if any(same(w) for w in ws[-4:-1]) else "short"


def loud_run(r, lo, hi, floor, need=5):
    """True if sound stays above the floor for need*10 ms somewhere between lo and hi (a syllable)."""
    n = 0
    for j in range(int(round(lo * 100)), int(round(hi * 100))):
        n = n + 1 if r[j] >= floor else 0
        if n >= need:
            return True
    return False


def first_pause(r, lo, hi, need=0.12):
    """(start, end) of the first quiet run of at least `need` s that begins in [lo, hi], else None."""
    floor = quiet_floor(r, lo)
    j = int(lo * 100)
    while j <= int(hi * 100) and j < len(r):
        k = j
        while k < len(r) and r[k] < floor:
            k += 1
        if k - j >= need * 100:
            return j / 100, k / 100
        j = k + 1
    return None


def find_end(r, audio, word_end, word, next_mid=None, lang="hu"):
    """(cut, status, earliest_whole) for a segment ending on `word`. The cut is the first chance after the word,
    never a later one: whisper does not hear a short next word ("és", "ez") cut off at the end of a clip, so a
    trial cut that still ends in `word` does not prove the next one has not started. status: 'clean' (quiet at
    the cut), 'tight' (speech runs on: listen, or end on another sentence) or 'UNVERIFIED' (word not confirmed)."""
    whole = None
    if model():
        for off in OFFSETS:
            what = heard(audio, word, word_end + off, lang)
            if what == "whole":
                whole = word_end + off
                break
            if what == "next":
                break
    floor = quiet_floor(r, word_end)
    start = whole if whole is not None else word_end
    # a quarter second of quiet is no consonant; use it only if no syllable lies between the word and it
    long = first_pause(r, word_end - 0.1, word_end + 0.5, need=0.25)
    if long and not loud_run(r, start, long[0], floor):
        cut = min(long[0] + 0.25, long[1] - 0.05)
    else:
        # never past the middle of the next word (whisper), or the captions and the ear get its beginning
        limit = word_end + 0.30 if next_mid is None else min(word_end + 0.30, next_mid - 0.02)
        limit = max(limit, start)
        dip = first_pause(r, max(start, word_end) - 0.02, limit, need=0.04)
        cut = min(dip[0] + 0.05, (dip[0] + dip[1]) / 2) if dip else max(start, word_end) + 0.06
        cut = min(max(cut, start), limit)
    if whole is None and model():
        status = "UNVERIFIED"
    elif not model():
        status = "UNVERIFIED"
    else:
        status = "clean" if r[int(cut * 100) - 2:int(cut * 100) + 2].mean() < floor else "tight"
    return cut, status, whole


def check(write, work="."):
    sys.stdout.reconfigure(encoding="utf-8")
    path = os.path.join(work, "reels.json")
    reels = json.load(open(path, encoding="utf-8"))
    tr = json.load(open(os.path.join(work, "transcript.json"), encoding="utf-8"))
    words = [w for seg in tr for w in seg["words"] if w["w"].strip()]
    audio = load_audio(os.path.join(work, "audio16k.wav"))
    r = rms_db(os.path.join(work, "audio16k.wav"))
    bad = 0
    for rid, spec in reels.items():
        for n, s in enumerate(spec["segments"]):
            a, b = s.get("words", s["src"])
            inside = [w for w in words if a - 0.01 <= (w["s"] + w["e"]) / 2 < b]
            if not inside:
                raise SystemExit(f"{rid} segment {n}: no words between {a} and {b}")
            last = inside[-1]
            k = words.index(last) + 1
            nxt = (words[k]["s"] + words[k]["e"]) / 2 if k < len(words) else None
            cut, status, first = find_end(r, audio, last["e"], last["w"], nxt)
            old = s["src"][1]
            short = first is not None and old < min(first, cut) - 0.02
            after = [w["w"] for w in words if last["e"] - 0.001 <= w["s"] and (w["s"] + w["e"]) / 2 < cut]
            bad += short
            print(f"{rid}.{n} {last['w']:18} end {old:8.2f} -> {cut:8.2f} ({cut - old:+.2f})  {status}"
                  + ("  CUTS THE WORD NOW" if short else "")
                  + (f"  INCLUDES NEXT WORD: {' '.join(after)}" if after else ""), flush=True)
            if write and "fix_b" not in s:
                s["words"] = [a, b]
                s["src"][1] = round(cut, 2)
    print(f"{bad} end edge(s) cut the word before this check")
    if write:
        shutil.copyfile(path, path + ".bak")
        json.dump(reels, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if "--check" not in sys.argv:
        raise SystemExit(__doc__)
    check("--write" in sys.argv)
