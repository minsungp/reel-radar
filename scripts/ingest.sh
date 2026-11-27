#!/usr/bin/env bash
# ingest.sh — take a short-form video apart for frame-by-frame study.
# usage: ingest.sh <url-or-local-file> <out_dir>
# env:   COP_COOKIES_FROM_BROWSER=chrome|firefox|safari|...  (opt-in, for logged-in-only posts)
#        COP_CUT_TH=0.05        scene-change threshold (lower = more cuts)
#        COP_WHISPER_MODEL=base  model name for openai-whisper
# Needs: ffmpeg, ffprobe, python3; yt-dlp for URLs; mlx_whisper OR whisper (optional, transcript).
# Output: ref.mp4 meta.txt probe.json frames/ cuts/ cuts.txt sheet-*.jpg audio.json loudness.txt spectrogram.png
set -euo pipefail

if [ $# -ne 2 ]; then echo "usage: $0 <url-or-local-file> <out_dir>" >&2; exit 2; fi
SRC="$1"; OUT="$2"

die()  { echo "error: $*" >&2; exit 1; }
warn() { echo "warning: $*" >&2; }
need() { command -v "$1" >/dev/null 2>&1 || die "'$1' not found. $2"; }

need ffmpeg  "Install: brew install ffmpeg  |  sudo apt install ffmpeg"
need ffprobe "It ships with ffmpeg: brew install ffmpeg  |  sudo apt install ffmpeg"
need python3 "Install Python 3 (stdlib only is needed)."
[ -f "$SRC" ] || need yt-dlp "Install: brew install yt-dlp  |  pipx install yt-dlp"

if [ -f "$SRC" ]; then SRC="$(cd "$(dirname "$SRC")" && pwd)/$(basename "$SRC")"; fi  # absolute before cd
mkdir -p "$OUT"/frames "$OUT"/cuts
cd "$OUT"

# 1. source + metadata
if [ -f ref.mp4 ]; then
  :  # already downloaded, reuse
elif [ -f "$SRC" ]; then
  cp "$SRC" ref.mp4
else
  ARGS=(--no-update -f 'bv*+ba/b' --merge-output-format mp4 --write-info-json -o 'ref.%(ext)s')
  if [ -n "${COP_COOKIES_FROM_BROWSER:-}" ]; then
    ARGS+=(--cookies-from-browser "$COP_COOKIES_FROM_BROWSER")
  fi
  yt-dlp "${ARGS[@]}" "$SRC" >dl.log 2>&1 || { tail -n 15 dl.log >&2; die "download failed (see $OUT/dl.log). Private/logged-in post? Try COP_COOKIES_FROM_BROWSER=chrome"; }
  rm -f dl.log
fi
[ -f ref.mp4 ] || die "no ref.mp4 after download (yt-dlp may have picked another container; check $OUT)"

ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of json ref.mp4 > probe.json
python3 - <<'PY' > meta.txt
import json, os
d = json.load(open('ref.info.json')) if os.path.exists('ref.info.json') else {}
if not d: print("source: local file (no platform metadata)")
for k in ['uploader','channel','upload_date','duration','view_count','like_count','comment_count','title','description']:
    print(f"{k}: {d.get(k)}")
PY

# 2. frames: 4 fps dense, plus one still per detected cut
ffmpeg -hide_banner -loglevel error -nostdin -y -i ref.mp4 -vf fps=4,scale=360:-2 frames/%04d.jpg
# low threshold on purpose: motion-graphic videos morph instead of hard-cutting
TH="${COP_CUT_TH:-0.05}"
ffmpeg -hide_banner -nostdin -i ref.mp4 -vf "scale=270:-2,select='gt(scene,$TH)',metadata=print:file=-" -an -f null - 2>/dev/null \
  | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > cuts.txt || true
i=0
while read -r t; do
  i=$((i+1))
  ffmpeg -hide_banner -loglevel error -nostdin -y -ss "$t" -i ref.mp4 -frames:v 1 -vf scale=540:-2 "cuts/$(printf %03d "$i")_${t}.jpg"
done < cuts.txt

# 3. contact sheets: 2 fps, 6x5 tiles = 15 s per sheet (sheet-01 = 0-15 s, cell k = k*0.5 s)
ffmpeg -hide_banner -loglevel error -nostdin -y -i ref.mp4 -vf "fps=2,scale=240:-2,tile=6x5" sheet-%02d.jpg

# 4. audio: transcript with word timestamps, loudness, spectrogram (SFX hits = vertical bright bands)
if [ -n "$(ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 ref.mp4)" ]; then
  ffmpeg -hide_banner -loglevel error -nostdin -y -i ref.mp4 -ac 1 -ar 16000 audio.wav
  if command -v mlx_whisper >/dev/null 2>&1; then
    mlx_whisper audio.wav --word-timestamps True --output-format json --output-dir . >whisper.log 2>&1 || warn "mlx_whisper failed (see whisper.log)"
  elif command -v whisper >/dev/null 2>&1; then
    whisper audio.wav --model "${COP_WHISPER_MODEL:-base}" --word_timestamps True --output_format json --output_dir . --fp16 False >whisper.log 2>&1 || warn "whisper failed (see whisper.log)"
  else
    warn "no whisper found -> no transcript (audio.json). Install: pip install mlx-whisper (Apple Silicon) or pip install openai-whisper"
  fi
  ffmpeg -hide_banner -nostdin -i ref.mp4 -af ebur128 -f null - 2>&1 | grep -A3 'Integrated loudness' > loudness.txt || true
  ffmpeg -hide_banner -loglevel error -nostdin -y -i ref.mp4 -lavfi "showspectrumpic=s=1800x400:legend=1:scale=log" spectrogram.png
else
  warn "video has no audio stream -> skipping transcript, loudness, spectrogram"
fi

echo "cuts: $(wc -l < cuts.txt | tr -d ' ') | frames: $(ls frames | wc -l | tr -d ' ') | sheets: $(ls sheet-*.jpg 2>/dev/null | wc -l | tr -d ' ')"
echo "done -> $(pwd)"
