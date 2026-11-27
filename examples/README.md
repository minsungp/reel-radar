# examples

`viral.example.json` is the input schema with **three fake placeholder rows**. The URLs are
`example.com`, the accounts and numbers are invented. No third-party video, thumbnail or scraped data
lives in this repo, and you shouldn't commit any either.

Try the pipeline without downloading anything:

```bash
examples/make-placeholder-videos.sh                      # 3 synthetic ffmpeg test videos
python3 scripts/board.py examples/viral.example.json --videos examples/placeholder-videos --out board.html
python3 scripts/board.py examples/viral.example.json --stats
```

Fields: `url` (required), `account`, `views`, `likes`, `comments`, `followers`, `first_line`,
`visual_style`, optional `group`, `id`, `file`. Numbers can be `1200000`, `"1.2M"`, `"450K"` or `"12,000"`.
The video for a row is `<videos dir>/<file>` or `<videos dir>/<id>.mp4`.
