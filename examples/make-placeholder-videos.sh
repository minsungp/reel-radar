#!/usr/bin/env bash
# Generates 3 synthetic 9:16 test videos (ffmpeg testsrc) matching viral.example.json,
# so you can try board.py without downloading anything.
# usage: examples/make-placeholder-videos.sh [out_dir]   (default: examples/placeholder-videos)
set -euo pipefail
command -v ffmpeg >/dev/null || { echo "error: ffmpeg not found (brew install ffmpeg | sudo apt install ffmpeg)" >&2; exit 1; }
OUT="${1:-$(dirname "$0")/placeholder-videos}"; mkdir -p "$OUT"
for id in ex01 ex02 ex03; do
  ffmpeg -hide_banner -loglevel error -nostdin -y -f lavfi -i "testsrc2=size=540x960:rate=30:duration=8" \
    -c:v libx264 -pix_fmt yuv420p "$OUT/$id.mp4"
done
echo "wrote 3 placeholder videos to $OUT"
