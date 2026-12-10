"""Find free sounds on Openverse and fetch one with its licence on record. Standard library only.

  python sound_search.py search "paper tear"                 effects, CC0 only
  python sound_search.py search "hopeful" --music --by       music (nearly all CC BY, so credit owed)
  python sound_search.py get <id> --out <job>/work --name tear

search lists candidates and downloads nothing. get downloads one into --out (never overwrites), checks it with
ffprobe and writes its provenance next to it: <file>.source.json (licence version, ready credit line), plus
<file>.sfx.json when sfxwright is installed. NC, ND and SA licences are never offered: these videos are published and edited.

The search words are sent to api.openverse.org: describe the sound only, never a name, a topic of the job or
anything from the footage. No account or key; anonymous requests are rate limited.

"preview" results (Freesound) are lossy MP3 previews, not the uploaded original. The original needs a free
Freesound login on the page URL.
"""
import argparse, glob, json, os, re, subprocess, sys, urllib.error, urllib.parse, urllib.request

API = "https://api.openverse.org/v1/audio/"
AGENT = "sound-search/1.0"
LICENCES = {"cc0": "cc0", "by": "cc-by"}  # Openverse name -> sfxwright name
TYPES = ("mp3", "wav", "flac", "ogg")
MAX_BYTES = 40 * 1024 * 1024


def fetch(url, limit):
    if not url.lower().startswith("https://"):
        raise SystemExit(f"refusing a non-https URL: {url}")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=30) as r:
            data = r.read(limit + 1)
    except urllib.error.HTTPError as e:
        hint = " (rate limit: wait a minute, or the daily limit is used up)" if e.code == 429 else ""
        raise SystemExit(f"HTTP {e.code} from {url}{hint}")
    except (urllib.error.URLError, TimeoutError) as e:
        raise SystemExit(f"no connection to {url}: {e}")
    if len(data) > limit:
        raise SystemExit(f"larger than {limit // 1048576} MB, not downloaded: {url}")
    return data


def is_preview(item):
    return "/previews/" in (item.get("url") or "")


def seconds(item):
    return (item.get("duration") or 0) / 1000


def search(a):
    q = {"q": a.query, "license": "cc0,by" if a.by else "cc0", "page_size": 20, "mature": "false"}
    # Freesound effects carry no category, so effects are picked by length; music has a category (Jamendo)
    if a.music:
        q["category"] = "music"
    else:
        q["length"] = "shortest,short"
    data = json.loads(fetch(API + "?" + urllib.parse.urlencode(q), 5 * 1048576))
    hits = [x for x in data.get("results", [])
            if x.get("license") in LICENCES and (not a.max_seconds or 0 < seconds(x) <= a.max_seconds)][:a.limit]
    if not hits:
        print("nothing found: try fewer or other words (one often works best)"
              + ("" if a.by else ", or --by to include CC BY (credit owed)"))
        return
    for x in hits:
        print(f"{x['id']}  {seconds(x):6.1f} s  {LICENCES[x['license']]:5}  {x.get('source')}"
              f"{' preview' if is_preview(x) else ''}\n    {x.get('title')} - {x.get('creator')}\n"
              f"    {x.get('foreign_landing_url')}")


def find_sfxwright():
    found = glob.glob(os.path.join(os.path.expanduser("~"), ".claude", "plugins", "cache", "*", "sfxwright", "*",
                                   "skills", "sfxwright", "scripts", "sfx.py"))
    version = lambda p: [int(n) for n in re.findall(r"\d+", os.path.normpath(p).split(os.sep)[-5])]
    return max(found, key=version) if found else None


def record(path, item):
    """Provenance beside the file. <file>.source.json is always written: it keeps the licence version and
    Openverse's ready credit line, which sfxwright's record does not. Returns the records written."""
    title = item.get("title") or "untitled"
    licence = LICENCES[item["license"]]
    with open(path + ".source.json", "w", encoding="utf-8") as f:
        json.dump({"licence": licence, "licence_version": item.get("license_version"),
                   "licence_url": item.get("license_url"), "title": title, "author": item.get("creator"),
                   "url": item.get("foreign_landing_url"), "attribution": item.get("attribution"),
                   "preview": is_preview(item)}, f, ensure_ascii=False, indent=1)
    written = [path + ".source.json"]
    sfx = find_sfxwright()
    if sfx:  # --opt=value, so a title that starts with "-" is not read as an option
        r = subprocess.run([sys.executable, "-B", sfx, "library", path, f"--licence={licence}", "--type=library",
                            f"--library=Openverse/{item.get('source')}",
                            f"--title={title}{' (lossy preview)' if is_preview(item) else ''}",
                            f"--author={item.get('creator') or 'unknown'}",
                            f"--url={item.get('foreign_landing_url') or ''}"], capture_output=True, text=True)
        if r.returncode == 0:
            written.append(path + ".sfx.json")
        else:
            print(f"sfxwright could not record it: {(r.stdout + r.stderr).strip()}")
    return written


def get(a):
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", a.id):
        raise SystemExit("id must be an Openverse id from search")
    item = json.loads(fetch(API + a.id + "/", 5 * 1048576))
    if item.get("license") not in LICENCES:
        raise SystemExit(f"licence '{item.get('license')}' is not allowed here (CC0 or CC BY only)")
    ext = (item.get("filetype") or os.path.splitext(urllib.parse.urlparse(item["url"]).path)[1][1:]).lower()
    if ext.startswith("mp3") or not ext:
        ext = "mp3"  # Jamendo calls its files mp31 / mp32
    if ext not in TYPES:
        raise SystemExit(f"unsupported file type: {ext}")
    stem = re.sub(r"[^A-Za-z0-9_-]+", "-", a.name or item.get("title") or "").strip("-")[:60] or a.id
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"{stem}.{ext}")
    if os.path.exists(path):
        raise SystemExit(f"{path} exists: pass another --name")
    data = fetch(item["url"], MAX_BYTES)
    with open(path, "xb") as f:
        f.write(data)
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                            "stream=codec_name", "-of", "csv=p=0", path], capture_output=True, text=True)
    if probe.returncode or not probe.stdout.strip():
        os.remove(path)
        raise SystemExit("the download is not a playable audio file; removed")
    written = record(path, item)
    print(f"saved {path}\nrecord {', '.join(written)}")
    if is_preview(item):
        print(f"LOSSY PREVIEW: the original is at {item.get('foreign_landing_url')}")
    if item["license"] == "by":
        print(f"CREDIT OWED (first comment of the post): {item.get('attribution')}")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--music", action="store_true")
    s.add_argument("--by", action="store_true", help="include CC BY (credit owed)")
    s.add_argument("--max-seconds", type=float)
    s.add_argument("--limit", type=int, default=8)
    s.set_defaults(run=search)
    g = sub.add_parser("get")
    g.add_argument("id")
    g.add_argument("--out", required=True)
    g.add_argument("--name")
    g.set_defaults(run=get)
    a = p.parse_args()
    a.run(a)


if __name__ == "__main__":
    main()
