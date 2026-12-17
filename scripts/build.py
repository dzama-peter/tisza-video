"""Build TISZA vertical reels (HyperFrames projects) from a transcript + reels.json.

Usage: copy build.py, edges.py and finalize.py into <job>/work/ and run  python build.py <reel-id>|all

Expected layout:
  <job>/tisza-frakcio-logo-vertical-blue.png / -grey.png   the logo variants (or taken from the skill's assets/)
  <job>/work/job.json             {"name": "Dr. Virágh Gabriella", "title": "Országgyűlési képviselő",
                                   "logo": "blue"|"grey", "fix": {"whisper word": "correct word"}}
  <job>/work/transcript.json      faster-whisper segments with word timings [{words:[{w,s,e}]}]
  <job>/work/speech_vertical.mp4  the speech at 1080x1920, made by make_vertical.py (fixed crop per camera shot,
                                  source frame rate, short GOP)
  <job>/work/outro.mp4            optional override; by default the skill's assets/outro-25fps.mp4 / -30fps.mp4
                                  is used, picked by the speech's frame rate
  <job>/work/gfx/<reel-id>.html   graphics layer per reel; {{t:SRC}} / {{t:SRC+off}} = output time of a
                                  source second, {{D}} = outro start, {{rest:SRC}} = time left until {{D}}
  <job>/work/reels.json           one spec per reel (see references/example-reels.json)
  <job>/work/<sfx>.mp3, music tracks  sfx not found here come from the skill's assets/sfx/

Spec keys: dir, segments[{src:[a,b], hl:[words], zoom?, raw?, fix_a?, fix_b?}], nocap[[a,b]],
insert_at[t], logo_off[[a,b]] (full-screen graphics), sfx[{file, at, vol, lane?}],
music{file, track, offset, at?, vol?}, tail (s of picture under the wipe, default 0.6),
tail_src (source second of a pause in the same shot, when the speaker gestures or starts the next
sentence right after the last word).

segments[].src are whisper times of the first word's start and the last word's end. The start is snapped to
real silence; the end is found and verified by edges.find_end, so that the last word is heard whole and the
next one is not; both are aligned outward to frame boundaries. "raw": true keeps them as given (only for edges
checked with edges.py --check); fix_a / fix_b override one edge by hand.
Segments butt together: there is no gap support, because a gap shows the navy background as a blue flash.

Per reel it writes <job>/<dir>/index.html (root data-fps = source fps), compositions/{captions,insert,gfx}.html,
captions.srt, timing.json, and cuts assets/speech.mp4 (denoise + 80 Hz high-pass, -14 LUFS) and the music bed
(-30 LUFS, 3 s in / 3.5 s out). Delete assets/speech.mp4 to force a re-cut.
Then: hyperframes check, snapshot, preview to the user, render -q delivery -o renders/delivery.mp4, finalize.py.
"""
import json, math, re, subprocess, sys, os, html, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from edges import rms_db, quiet_edge, find_end, load_audio  # noqa: E402
BASE = os.path.dirname(ROOT)
# this script runs from <job>/work/, so the skill's folder comes from skill_dir.txt (plugin installs live elsewhere)
_PTR = os.path.join(ROOT, "skill_dir.txt")
SKILL_DIR = (open(_PTR, encoding="utf-8-sig").read().strip() if os.path.exists(_PTR)
             else os.path.join(os.path.expanduser("~"), ".claude", "skills", "tisza-video"))
SKILL_ASSETS = os.path.join(SKILL_DIR, "assets")
W, H = 1080, 1920
JOB = json.load(open(os.path.join(ROOT, "job.json"), encoding="utf-8"))
NAME, TITLE = JOB["name"], JOB["title"]
SPEECH = os.path.join(ROOT, "speech_vertical.mp4")


def probe_fps(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    n, d = r.split("/")
    return int(n) / int(d)


FPS = probe_fps(SPEECH)


def asset(name):
    """A file from <job>/work/ if present (job-specific override), else from the skill's assets/ or assets/sfx/."""
    for d in (ROOT, SKILL_ASSETS, os.path.join(SKILL_ASSETS, "sfx")):
        f = os.path.join(d, name)
        if os.path.exists(f):
            return f
    raise SystemExit(f"{name} not found in {ROOT} or {SKILL_ASSETS}")


def outro_file():
    if os.path.exists(os.path.join(ROOT, "outro.mp4")):
        return os.path.join(ROOT, "outro.mp4")
    return asset(f"outro-{round(FPS)}fps.mp4")  # bundled outros: 25 and 30 fps, matched to the speech


OUTRO = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    outro_file()], capture_output=True, text=True, check=True).stdout), 3)

words_all = []
for seg in json.load(open(os.path.join(ROOT, "transcript.json"), encoding="utf-8")):
    for w in seg["words"]:
        t = w["w"].strip()
        if t:
            words_all.append({"t": JOB.get("fix", {}).get(t, t), "s": w["s"], "e": w["e"]})

# glue suffix tokens like "-e" onto the previous word
i = 1
while i < len(words_all):
    if words_all[i]["t"].startswith("-"):
        words_all[i - 1]["t"] += words_all[i]["t"]
        words_all[i - 1]["e"] = words_all[i]["e"]
        del words_all[i]
    else:
        i += 1


SHORT = {"a", "az", "és", "hogy", "nem", "is", "de", "ha", "egy", "meg", "s", "vagy", "mert", "mint"}


def norm(t):
    return re.sub(r"[^\wáéíóöőúüű]", "", t.lower())


def words_in(a, b):
    # a word belongs to a segment when its midpoint lies inside it
    return [w for w in words_all if a <= (w["s"] + w["e"]) / 2 < b]


_RMS = None


def rms():
    global _RMS
    if _RMS is None:
        wav = os.path.join(ROOT, "audio16k.wav")
        if not os.path.exists(wav):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SPEECH, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
        _RMS = rms_db(wav)
    return _RMS


def frame(t, way=round):
    return round(way(t * FPS - 1e-6 if way is math.ceil else t * FPS + 1e-6) / FPS, 4)


def end_frame(b, last):
    """Round an end up to a frame, or down when rounding up would reach the middle of the next word."""
    k = words_all.index(last) + 1
    up = frame(b, math.ceil)
    if k < len(words_all) and up >= (words_all[k]["s"] + words_all[k]["e"]) / 2:
        return frame(b, math.floor)
    return up


def snap(segs):
    """Set each segment edge so no word is cut, then align outward to frames. The end edge is verified by
    edges.find_end (see there); raw / fix_a / fix_b keep hand-set values, and are warned about when tight."""
    r = rms()
    audio = load_audio(os.path.join(ROOT, "audio16k.wav"))
    for s in segs:
        if "pad_before" in s:
            raise SystemExit("pad_before is gone: a gap between clips shows the navy background as a blue flash")
        ws = words_in(*s.get("words", s["src"]))
        if not ws:
            raise SystemExit(f"no words in segment {s['src']}")
        if s.get("raw"):
            a, b = s["src"]
            if b < ws[-1]["e"] - 0.05:
                print(f"WARNING: end {b} leaves no room after '{ws[-1]['t']}': run edges.py --check")
            s["src"] = [frame(a, math.floor), end_frame(b, ws[-1])]
            continue
        i0 = words_all.index(ws[0])
        prev_e = words_all[i0 - 1]["e"] if i0 else 0.0
        a = s.get("fix_a")
        if a is None:
            qa = quiet_edge(r, ws[0]["s"], -1, limit=0.6)
            a = qa - 0.04 if qa is not None and qa > prev_e - 0.2 else ws[0]["s"] - 0.12
            a = max(a, prev_e + 0.02)
        b = s.get("fix_b")
        if b is None:
            k = words_all.index(ws[-1]) + 1
            nxt = (words_all[k]["s"] + words_all[k]["e"]) / 2 if k < len(words_all) else None
            b, status, _ = find_end(r, audio, ws[-1]["e"], ws[-1]["t"], nxt)
            if status != "clean":
                print(f"WARNING: end of segment on '{ws[-1]['t']}' is {status} at {b:.2f}: listen to it")
        s["src"] = [frame(a, math.floor), end_frame(b, ws[-1])]


def caption_groups(segments, nocap=()):
    """Return caption groups in output time: [{start,end,lines:[[{t,hl}]]}].
    Group = up to 2 lines x max 5 words; break at sentence end or 0.15 s pause."""
    groups, out_t = [], 0.0
    for seg in segments:
        a, b = seg["src"]
        hl = {norm(x) for x in seg.get("hl", [])}
        used_hl = set()
        ws = words_in(a, b)
        cur = []

        lines = [[]]  # current group, up to 2 lines

        def llen(ln):
            return sum(len(x["t"]) for x in ln) + max(len(ln) - 1, 0)

        def flush():
            if not lines[0]:
                return
            flat = [w for ln in lines for w in ln]
            groups.append({
                "start": round(flat[0]["s"] - a + out_t, 3),
                "end": round(flat[-1]["e"] - a + out_t, 3),
                "lines": [[{"t": w["t"], "hl": w["hl"], "s": round(w["s"] - a + out_t, 3)} for w in ln] for ln in lines if ln],
            })
            lines.clear()
            lines.append([])

        for i, w in enumerate(ws):
            nw = norm(w["t"])
            is_hl = nw in hl and nw not in used_hl
            if is_hl:
                used_hl.add(nw)
            item = {**w, "hl": is_hl}
            ln = lines[-1]
            # a line holds at most 5 words / 20 characters; a third line starts a new group
            rest = 0  # words left in this sentence after this one
            for x in ws[i + 1:]:
                rest += 1
                if x["t"][-1] in ".!?":
                    break
            last_word = rest == 0 or (i + 1 < len(ws) and ws[i]["t"][-1] in ".!?")
            limit = 27 if last_word else 20  # never leave one word alone on the next caption
            if ln and (len(ln) >= 5 + last_word or llen(ln + [item]) > limit):
                if len(lines) == 2:
                    flush()
                else:
                    lines.append([])
            lines[-1].append(item)
            end_sentence = w["t"][-1] in ".!?"
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            pause = nxt and nxt["s"] - w["e"] >= 0.15
            nwords = sum(len(x) for x in lines)
            if end_sentence or (pause and nwords >= 4 and len(lines) == 2):
                flush()
        flush()
        out_t += b - a
    # a lone sentence-final word borrows the previous word so it never stands alone
    for p, g in zip(groups, groups[1:]):
        if sum(len(l) for l in g["lines"]) == 1 and p["lines"][-1][-1]["t"][-1] not in ".!?,":
            w = p["lines"][-1].pop()
            if not p["lines"][-1]:
                p["lines"].pop()
            g["lines"][0].insert(0, w)
            g["start"] = w["s"]
            p["end"] = w["s"]
    # no widows: a short word (a, az, és, hogy, nem...) never ends a line, it goes with the next word
    for k, g in enumerate(groups):
        ls = g["lines"]
        while len(ls) == 2 and len(ls[0]) > 1 and norm(ls[0][-1]["t"]) in SHORT and ls[0][-1]["t"][-1] not in ".!?,;:":
            ls[1].insert(0, ls[0].pop())
        while k + 1 < len(groups) and norm(ls[-1][-1]["t"]) in SHORT and ls[-1][-1]["t"][-1] not in ".!?,;:" and sum(map(len, ls)) > 1:
            last = ls[-1].pop()
            if not ls[-1]:
                ls.pop()
            groups[k + 1]["lines"][0].insert(0, last)
            groups[k + 1]["start"] = last["s"]
            g["end"] = last["s"]
    groups = [g for g in groups if not any(x <= g["start"] < y for x, y in nocap)]
    # stretch each group to just before the next one so captions don't blink
    for g, nx in zip(groups, groups[1:]):
        g["end"] = round(min(nx["start"] - 0.06, g["end"] + 0.35), 3)
    groups[-1]["end"] = round(groups[-1]["end"] + 0.3, 3)
    return groups


CAPTION_CSS = """
#root { position: absolute; inset: 0; pointer-events: none; }
.cg { position: absolute; left: 0; right: 0; top: 1010px; text-align: center; opacity: 0; }
.cl { display: block; font-family: 'Poppins', sans-serif; font-weight: 800; font-size: 74px;
      line-height: 1.12; letter-spacing: 0.005em; text-transform: uppercase; color: #fff;
      text-shadow: 0 3px 0 rgba(0,0,0,.55), 0 4px 18px rgba(0,0,0,.85), 0 0 3px rgba(0,0,0,.9); }
.cl .w { display: inline-block; margin: 0 0.12em; }
.cl .hl { color: #88E8FF; }
.cl .fz { color: #FD8100; }
"""


def captions_html(groups):
    parts = []
    for i, g in enumerate(groups):
        lines = "".join(
            '<span class="cl">' + "".join(
                f'<span class="w{" hl" if w["hl"] else ""}{" fz" if norm(w["t"]) == "fidesz" else ""}">{html.escape(w["t"])}</span>' for w in ln
            ) + "</span>" for ln in g["lines"])
        parts.append(f'    <div id="cap-{i}" class="cg">{lines}</div>')
    js = []
    for i, g in enumerate(groups):
        s, e = max(g["start"] - 0.05, 0.12), g["end"]
        js.append(f'tl.fromTo("#cap-{i}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.16,ease:"power2.out"}},{s:.3f});'
                  f'tl.to("#cap-{i}",{{opacity:0,duration:0.1,ease:"power2.in"}},{e - 0.1:.3f});'
                  f'tl.set("#cap-{i}",{{opacity:0,visibility:"hidden"}},{e:.3f});')
    return f"""<template>
  <style>{CAPTION_CSS}</style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(parts)}
  </div>
  <script>
    document.querySelectorAll("#root .cl").forEach((el) => {{
      let fs = 74;
      el.style.whiteSpace = "nowrap";
      el.style.display = "inline-block";
      while (el.scrollWidth > 840 && fs > 46) {{ fs -= 2; el.style.fontSize = fs + "px"; }}
      el.style.display = "block";
    }});
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + j for j in js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


def insert_html():
    """The name insert: the team's "Lower third NEW" (assets/lower-third/insert-template.html, rebuilt from the
    Motion template in assets/lower-third/source/). A copy at <job>/work/insert-template.html overrides it."""
    for d in (ROOT, os.path.join(SKILL_ASSETS, "lower-third")):
        f = os.path.join(d, "insert-template.html")
        if os.path.exists(f):
            return open(f, encoding="utf-8").read()
    raise SystemExit("insert-template.html not found (expected in assets/lower-third/)")


def src2out(segs, t):
    """Map a source time to output time (first segment containing it)."""
    o = 0.0
    for sg in segs:
        a, b = sg["src"]
        if a <= t <= b:
            return round(o + t - a, 3)
        o += b - a
    raise ValueError(f"{t} not in any segment")


def subst(text, segs, extra):
    text = re.sub(r"\{\{t:([\d.]+)([+-][\d.]+)?\}\}",
                  lambda m: f"{src2out(segs, float(m.group(1))) + float(m.group(2) or 0):.3f}", text)
    if "D" in extra:
        text = re.sub(r"\{\{rest:([\d.]+)\}\}", lambda m: f"{extra['D'] - src2out(segs, float(m.group(1))):.3f}", text)
    for k, v in extra.items():
        text = text.replace("{{" + k + "}}", str(v))
    return text


def zoom_css(z):
    """Static punch-in (a jump cut inside one shot reads as intentional)."""
    return f"; transform: scale({z}); transform-origin: 600px 520px" if z and z != 1 else ""


def logo_file():
    v = JOB.get("logo", "blue")  # one variant for the whole video: blue on light footage, grey on dark
    for d in (BASE, SKILL_ASSETS):
        f = os.path.join(d, f"tisza-frakcio-logo-vertical-{v}.png")
        if os.path.exists(f):
            return f
    raise SystemExit(f"logo variant '{v}' not found in {BASE}")


def build(rid, spec):
    proj = os.path.join(BASE, spec["dir"])
    os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)
    os.makedirs(os.path.join(proj, "assets", "sfx"), exist_ok=True)
    segs = spec["segments"]
    snap(segs)
    tail = spec.get("tail", 0.6)  # picture under the wipe, normal speed, muted
    last_b = segs[-1]["src"][1]
    ta = spec.get("tail_src", last_b)
    lo = max(0.0, min([s["src"][0] for s in segs] + [ta]) - 0.5)
    hi = max([s["src"][1] for s in segs] + [ta]) + tail + 1.0
    speech = os.path.join(proj, "assets", "speech.mp4")
    if not os.path.exists(speech):  # stream-accurate cut at the source frame rate; no -r: never 25 -> 30
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{lo:.3f}", "-to", f"{hi:.3f}", "-i", SPEECH,
                        "-c:v", "libx264", "-crf", "17", "-g", str(round(FPS)), "-pix_fmt", "yuv420p",
                        "-af", "highpass=f=80,afftdn=nr=10:nf=-40,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000",
                        "-c:a", "aac", "-b:a", "192k", speech], check=True)
    shutil.copy(logo_file(), os.path.join(proj, "assets", "logo.png"))
    outro = os.path.join(proj, "assets", "outro.mp4")
    if not os.path.exists(outro):
        shutil.copy(outro_file(), outro)
    for x in spec.get("sfx", []):
        shutil.copy(asset(x["file"]), os.path.join(proj, "assets", "sfx", x["file"]))
    for f in spec.get("copy", []):
        shutil.copy(f["from"], os.path.join(proj, f["to"]))

    groups = caption_groups(segs, spec.get("nocap", []))
    speech_len = round(sum(s["src"][1] - s["src"][0] for s in segs), 3)
    outro_at = round(speech_len + tail, 3)
    dur = round(outro_at + OUTRO, 3)

    m = spec.get("music")
    if m:  # bed cut to the reel's exact length: -30 LUFS, 3 s fade in, 3.5 s fade out
        n = dur - m.get("at", 0)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(m["offset"]), "-t", f"{n:.3f}", "-i", asset(m["track"]), "-vn",
                        "-af", f"loudnorm=I=-30:TP=-6:LRA=7,afade=t=in:d=3:curve=qsin,afade=t=out:st={n - 3.5:.3f}:d=3.5:curve=qsin",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "160k", os.path.join(proj, "assets", m["file"])], check=True)
    open(os.path.join(proj, "compositions", "captions.html"), "w", encoding="utf-8").write(captions_html(groups))
    ins_len = spec.get("insert_len", 5.5)  # in ~1.7 s, hold, out 1.35 s; under 4.7 s the exit starts before the band has filled
    open(os.path.join(proj, "compositions", "insert.html"), "w", encoding="utf-8").write(
        insert_html().replace("__DUR__", f"{ins_len}").replace("__NAME__", html.escape(NAME)).replace("__TITLE__", html.escape(TITLE)))

    # speech: one <video> per segment, butted together (no gaps)
    vids, t = [], 0.0
    for i, s in enumerate(segs):
        a, b = s["src"]
        # short fades on every clip so a seam never clicks; outside the f-string: Python < 3.12 forbids \ there
        fade = 'data-fade-in="0.015" data-fade-out="0.04" '
        vids.append(f'''      <video id="sp{i}" class="clip spv" src="assets/speech.mp4" data-start="{t:.3f}" data-duration="{b - a:.3f}"
        data-media-start="{a - lo:.3f}" data-track-index="0" data-has-audio="true" data-volume="{spec.get("speech_gain", 1)}"
        {fade}playsinline style="z-index:1{zoom_css(s.get("zoom"))}"></video>''')
        t += b - a
    # tail: the shot keeps playing at normal speed, muted, under the wipe (from tail_src if the speaker moves on)
    vids.append(f'''      <video id="sptail" class="clip spv" src="assets/speech.mp4" data-start="{t:.3f}" data-duration="{tail + 0.1:.3f}"
        data-media-start="{ta - lo:.3f}" data-track-index="0" muted playsinline style="z-index:1{zoom_css(segs[-1].get("zoom"))}"></video>''')
    wipe_at = round(max(speech_len - 0.05, outro_at - 0.6), 3)
    spec.setdefault("sfx", [])
    spec["sfx"] = [x for x in spec["sfx"] if x["file"] != "whoosh.mp3"] + [{"file": "whoosh.mp3", "at": round(wipe_at + 0.05, 3), "vol": 0.3, "lane": 1}]
    shutil.copy(asset("whoosh.mp3"), os.path.join(proj, "assets", "sfx", "whoosh.mp3"))
    audio = []
    for x in spec["sfx"]:
        if isinstance(x["at"], str):
            x["at"] = float(subst(x["at"], segs, {}))
    for i, x in enumerate(spec["sfx"]):
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  asset(x["file"])], capture_output=True, text=True).stdout)
        d = min(d, dur - x["at"])
        audio.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{x["file"]}" data-start="{x["at"]:.3f}" data-duration="{d:.3f}" '
                     f'data-track-index="{5 + x.get("lane", 0)}" data-volume="{x.get("vol", 0.5)}"></audio>')
    if m:  # level and fades are baked into the file
        audio.append(f'      <audio id="music" class="clip" src="assets/{m["file"]}" data-start="{m.get("at", 0):.3f}" '
                     f'data-duration="{dur - m.get("at", 0):.3f}" data-track-index="7" data-volume="{m.get("vol", 1)}"></audio>')
    off = sorted((float(subst(str(a), segs, {})), float(subst(str(b), segs, {}))) for a, b in spec.get("logo_off", []))
    spans, cur = [], 0.0
    for a, b in off:
        if a > cur:
            spans.append((cur, a))
        cur = max(cur, b)
    if cur < wipe_at:
        spans.append((cur, wipe_at))
    logos = "".join(f'''      <div id="logo{i}" class="clip logo" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="5" data-layout-allow-overlap style="z-index:8"><img src="assets/logo.png" alt="TISZA frakció" /></div>
''' for i, (a, b) in enumerate(spans))
    inserts = "".join(
        f'''      <div id="ins{i}" data-composition-id="insert" data-composition-src="compositions/insert.html" data-start="{a:.3f}"
        data-duration="{ins_len}" data-track-index="3" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:5"></div>
''' for i, a in enumerate(spec.get("insert_at", [3.0])))
    fps_attr = f"{round(FPS)}" if abs(FPS - round(FPS)) < 0.01 else f"{round(FPS * 1001)}/1001"
    page = f"""<!doctype html>
<html lang="hu" data-composition-variables='[{{"id":"speakerName","type":"string","label":"Név","default":"{html.escape(NAME)}"}},{{"id":"speakerTitle","type":"string","label":"Titulus","default":"{html.escape(TITLE)}"}}]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --cyan: #88E8FF; --navy: #0E163D; --blue: #253BA3; --grey: #EDEDED; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #0E163D; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: 'Poppins', sans-serif; }}
      .logo {{ position: absolute; left: 64px; top: 184px; line-height: 0; }}
      .logo img {{ height: 130px; width: auto; display: block; }}
      #wipe {{ position: absolute; inset: 0; overflow: hidden; }}
      #wipe-in {{ position: absolute; inset: 0; background: linear-gradient(180deg, #172641 0%, #253c58 50%, #31546f 100%); }}
      #wipe-edge {{ position: absolute; left: 0; right: 0; top: 0; height: 10px; background: #88E8FF; }}
      .spv, #outro {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-fps="{fps_attr}" data-width="{W}" data-height="{H}">
{chr(10).join(vids)}
      <div id="gfx" data-composition-id="gfx" data-composition-src="compositions/gfx.html" data-start="0"
        data-duration="{outro_at}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0"
        data-duration="{speech_len + 0.3:.3f}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:4"></div>
{inserts}{logos}      <div id="wipe" class="clip" data-start="{wipe_at}" data-duration="{round(outro_at - wipe_at + 0.05, 3)}" data-track-index="4" data-layout-ignore style="z-index:9"><div id="wipe-in"><div id="wipe-edge"></div></div></div>
      <video id="outro" class="clip" src="assets/outro.mp4" data-start="{outro_at}" data-duration="{OUTRO}" data-track-index="0" muted playsinline style="z-index:10"></video>
{chr(10).join(audio)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#wipe-in", {{ yPercent: 100 }}, {{ yPercent: 0, duration: 0.55, ease: "power3.inOut" }}, {wipe_at});
      tl.fromTo("#wipe-edge", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.12, ease: "power1.out" }}, {wipe_at + 0.45});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(page)
    gfx = os.path.join(ROOT, "gfx", f"{rid}.html")
    if os.path.exists(gfx):
        open(os.path.join(proj, "compositions", "gfx.html"), "w", encoding="utf-8").write(
            subst(open(gfx, encoding="utf-8").read(), segs, {"D": outro_at, "S": speech_len}))
    else:
        print(f"{rid}: no gfx/{rid}.html - the cover/hook and graphics layer is missing")
    # .srt with the on-screen text (ALL CAPS) and the burned-in timing
    def ts(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    with open(os.path.join(proj, "captions.srt"), "w", encoding="utf-8") as f:
        for n, g in enumerate(groups, 1):
            text = "\n".join(" ".join(w["t"] for w in ln).upper() for ln in g["lines"])
            f.write(f"{n}\n{ts(g['start'])} --> {ts(g['end'])}\n{text}\n\n")
    json.dump({"duration": dur, "fps": FPS, "speech_len": speech_len, "outro_at": outro_at,
               "cuts": [s["src"] for s in segs], "groups": groups},
              open(os.path.join(proj, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{rid}: {dur:.2f}s (speech {speech_len:.2f}s @ {FPS:g} fps), cuts {[s['src'] for s in segs]}, "
          f"{len(groups)} caption groups -> {spec['dir']}")


if __name__ == "__main__":
    reels = json.load(open(os.path.join(ROOT, "reels.json"), encoding="utf-8"))
    for rid, spec in reels.items():
        if sys.argv[1] in ("all", rid):
            build(rid, spec)
