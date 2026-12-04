"""Two-pass loudnorm each delivery render to -14 LUFS / -1 dBTP, video stream copied, into kesz/."""
import json, re, subprocess, os, sys, shutil

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {"reel1-szurovizsgalat": "1_szurovizsgalat", "reel2-gyermekvallalas": "2_gyermekvallalas",
         "reel3-plakat": "3_plakat_vagy_eredmeny", "reel4-elso-szules": "4_az_elso_szules",
         "reel5-hol-szulettel": "5_hol_szulettel", "reel6-luxuscikk": "6_luxuscikk"}

for proj, name in NAMES.items():
    src = os.path.join(BASE, proj, "renders", "delivery.mp4")
    if not os.path.exists(src):
        print(f"{proj}: missing render"); continue
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json",
                         "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", p1)[-1])
    af = (f"loudnorm=I=-14:TP=-1.6:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit={{lim}}:level=false:attack=1:release=50")  # limiter: loudnorm goes dynamic when a peak blocks linear gain
    out = os.path.join(BASE, "kesz", f"{name}.mp4")
    srt = os.path.join(BASE, proj, "captions.srt")
    if os.path.exists(srt):
        shutil.copy(srt, os.path.join(BASE, "kesz", f"{name}.srt"))
    for lim in (0.85, 0.78, 0.7):  # AAC can push inter-sample peaks over the limiter: lower the ceiling until TP <= -1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "copy", "-af", af.format(lim=lim), "-ar", "48000",
                        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]
        tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]
        if float(tp) <= -1.0:
            break
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,r_frame_rate",
                        "-of", "compact=p=0", out], capture_output=True, text=True).stdout.split()
    print(f"{name}.mp4  I={i} LUFS  TP={tp} dBFS  {' '.join(d)}")
