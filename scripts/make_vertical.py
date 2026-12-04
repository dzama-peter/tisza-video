"""Cut a 16:9 feed into 1080x1920 with ONE fixed crop per camera shot (a tracking crop slides and stutters).

usage: python make_vertical.py <src.mp4> <out.mp4> <shots.json>
       python make_vertical.py --detect <src.mp4>      prints camera-cut times to start shots.json from
shots.json: [[start, end, cx], ...] covering the span to keep, cx = crop centre x in source px
(centre of the speaker's range within that shot). The crop is full height, so wide chamber shots
are not punched into. Output keeps the source frame rate (no 25 -> 30 conversion) with short GOPs.
"""
import json, re, subprocess, sys


def probe(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "json", src], capture_output=True, text=True, check=True).stdout
    s = json.loads(r)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], int(n) / int(d)


if sys.argv[1] == "--detect":
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", sys.argv[2], "-an", "-vf", "select='gt(scene,0.3)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    print(" ".join(f"{float(t):.2f}" for t in re.findall(r"pts_time:([\d.]+)", r)))
    sys.exit()

src, out, shots = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
sw, sh, fps = probe(src)
w = round(sh * 9 / 16) // 2 * 2
parts = []
for i, (a, b, cx) in enumerate(shots):
    x = max(0, min(sw - w, round(cx - w / 2)))
    parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={w}:{sh}:{x}:0,scale=1080:1920:flags=lanczos,setsar=1[v{i}]")
fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(shots))) + f"concat=n={len(shots)}:v=1:a=0[v]"
a0, b1 = shots[0][0], shots[-1][1]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                "-af", f"atrim={a0}:{b1},asetpts=PTS-STARTPTS", "-fps_mode", "cfr", "-c:v", "libx264", "-crf", "16",
                "-preset", "fast", "-g", str(round(fps)), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out], check=True)
print(f"{out}: {fps:g} fps, crop {w}x{sh} per shot")
