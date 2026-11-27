#!/usr/bin/env python3
"""board.py — build a self-contained visual taste board (board.html) from a JSON list of videos.

    board.py data.json --videos DIR [--out board.html] [--title T]
    board.py data.json --stats            # numbers only, no ffmpeg/videos needed

Each JSON row: url, account, views, likes, comments, followers, first_line, visual_style
(all optional except url) plus optional `group`, `id`, `file`.
The video for a row is DIR/<file> if `file` is set, else DIR/<id>.mp4 (id defaults to v01, v02, ...).
Each card loops the first 6 s and shows a 6-frame strip across the whole video.
Stdlib only; needs ffmpeg + ffprobe on PATH (except with --stats).
"""
import argparse, base64, html, json, os, shutil, statistics, subprocess, sys
from collections import OrderedDict


def num(v):
    """'1.2M' / '345K' / '1,234' / 1234 -> float, else None."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(",", "").upper()
    mult = {"K": 1e3, "M": 1e6, "B": 1e9}.get(s[-1:], 1)
    try:
        return float(s[:-1] if mult != 1 else s) * mult
    except ValueError:
        return None


def fmt(v):
    n = num(v)
    if n is None:
        return "—"
    if n >= 1e6:
        return f"{n / 1e6:.1f}M"
    if n >= 1e3:
        return f"{n / 1e3:.0f}K"
    return f"{n:.0f}"


def load(path):
    rows = json.load(open(path, encoding="utf-8"))
    if not isinstance(rows, list):
        sys.exit("error: JSON must be a list of video objects")
    for i, r in enumerate(rows):
        r.setdefault("id", f"v{i + 1:02d}")
        r["group"] = r.get("group") or "All videos"
    return rows


def grouped(rows):
    g = OrderedDict()
    for r in rows:
        g.setdefault(r["group"], []).append(r)
    for k in g:  # biggest first inside each group
        g[k].sort(key=lambda r: -(num(r.get("views")) or 0))
    return g


def median(xs):
    return statistics.median(xs) if xs else None


def stats(rows):
    out = []
    for name, rs in grouped(rows).items():
        views = [num(r.get("views")) for r in rs if num(r.get("views")) is not None]
        vpf = [num(r["views"]) / num(r["followers"]) for r in rs
               if num(r.get("views")) is not None and (num(r.get("followers")) or 0) > 0]
        cpl = [num(r["comments"]) / num(r["likes"]) for r in rs
               if num(r.get("comments")) is not None and (num(r.get("likes")) or 0) > 0]
        out.append({"group": name, "n": len(rs), "median_views": median(views),
                    "median_views_per_follower": median(vpf), "median_comments_per_like": median(cpl)})
    return out


def print_stats(rows):
    def f(v, p=""):
        return "n/a" if v is None else (fmt(v) if p == "k" else f"{v:.2f}")
    print(f"{'group':<32} {'n':>3} {'med views':>10} {'views/follower':>15} {'comments/likes':>15}")
    for s in stats(rows):
        print(f"{s['group'][:32]:<32} {s['n']:>3} {f(s['median_views'], 'k'):>10} "
              f"{f(s['median_views_per_follower']):>15} {f(s['median_comments_per_like']):>15}")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"{' '.join(cmd[:3])}... failed:\n{p.stderr[-600:]}")
    return p.stdout


def make_assets(src, cache, key):
    """-> (preview_mp4, strip_jpg) paths, cached by key."""
    prev, strip = os.path.join(cache, f"{key}.mp4"), os.path.join(cache, f"{key}.jpg")
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y"]
    if not os.path.exists(prev):
        run(base + ["-i", src, "-t", "6", "-vf", "scale=270:-2,fps=24", "-c:v", "libx264",
                    "-crf", "33", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", prev])
    if not os.path.exists(strip):
        dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                         "-of", "csv=p=0", src]).strip() or 0) or 1.0
        run(base + ["-i", src, "-vf", f"fps=6/{dur},scale=180:-2,tile=6x1", "-frames:v", "1",
                    "-q:v", "5", strip])
    return prev, strip


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def safe_url(u):
    u = str(u or "")
    return u if u.startswith(("http://", "https://")) else "#"


def card(r, prev, strip):
    e = lambda v: html.escape(str(v if v not in (None, "") else "—"))
    return (f'<article><div class="vid"><video src="{b64(prev, "video/mp4")}" autoplay muted loop playsinline></video>'
            f'<span class="id">{e(r["id"])}</span></div>'
            f'<div class="meta"><b>{fmt(r.get("views"))}</b> · '
            f'<a href="{html.escape(safe_url(r.get("url")))}" target="_blank" rel="noopener noreferrer">{e(r.get("account"))}</a></div>'
            f'<div class="hook">“{e(r.get("first_line"))}”</div>'
            f'<img class="strip" src="{b64(strip, "image/jpeg")}" alt="6 frames across the whole video">'
            f'<div class="st">{html.escape(r.get("visual_style") or "")}</div></article>')


CSS = """
:root{--bg:#f6f3ee;--card:#fff;--ink:#1d1b18;--mute:#77716a;--acc:#e8590c;--line:#e6e0d8}
@media (prefers-color-scheme:dark){:root{--bg:#151311;--card:#1f1c19;--ink:#f2eee8;--mute:#a29a90;--line:#302b26}}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 -apple-system,system-ui,sans-serif;padding:24px 16px}
h1{font-size:22px;margin:0 0 4px}.sub{color:var(--mute);margin:0 0 28px}
h2{font-size:17px;margin:36px 0 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}
article{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.vid{position:relative;aspect-ratio:9/16;background:#000}video{width:100%;height:100%;object-fit:cover;display:block}
.id{position:absolute;top:8px;left:8px;background:var(--acc);color:#fff;font:600 12px ui-monospace,monospace;padding:2px 7px;border-radius:6px}
.meta{padding:9px 10px 0}.meta b{color:var(--acc)}.meta a{color:var(--ink)}
.hook{padding:4px 10px;font-weight:600}.strip{width:100%;display:block;margin-top:6px}
.st{padding:6px 10px 10px;color:var(--mute);font-size:12px}
"""


def build(rows, videos, out, title, cache):
    os.makedirs(cache, exist_ok=True)
    sections, shown = [], 0
    for name, rs in grouped(rows).items():
        cards = []
        for r in rs:
            src = os.path.join(videos, r.get("file") or f'{r["id"]}.mp4')
            if not os.path.exists(src):
                print(f"skip {r['id']}: {src} not found", file=sys.stderr)
                continue
            cards.append(card(r, *make_assets(src, cache, r["id"])))
        if cards:
            shown += len(cards)
            sections.append(f'<section><h2>{html.escape(name)} · {len(cards)}</h2><div class="grid">{"".join(cards)}</div></section>')
    page = (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body><h1>{html.escape(title)} · {shown} videos</h1>'
            f'<p class="sub">Each card loops the first 6 seconds; the strip shows 6 frames across the whole video.</p>'
            f'{"".join(sections)}</body></html>')
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    return shown


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", help="JSON list of videos")
    ap.add_argument("--videos", default="downloads", help="dir with the video files (default: downloads)")
    ap.add_argument("--out", default="board.html")
    ap.add_argument("--title", default="Reel taste board")
    ap.add_argument("--cache", help="preview/strip cache dir (default: <out dir>/.board-cache)")
    ap.add_argument("--stats", action="store_true", help="print median views, views/followers, comments/likes per group and exit")
    a = ap.parse_args(argv)
    rows = load(a.data)
    if a.stats:
        print_stats(rows)
        return 0
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"error: '{tool}' not found. Install: brew install ffmpeg | sudo apt install ffmpeg")
    cache = a.cache or os.path.join(os.path.dirname(os.path.abspath(a.out)), ".board-cache")
    n = build(rows, a.videos, a.out, a.title, cache)
    print(f"{a.out}: {n} videos, {os.path.getsize(a.out) // 1024} KB")
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())
