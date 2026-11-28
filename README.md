# reel-radar

> Point it at viral short-form videos. Get a visual taste board and a frame-by-frame anatomy of why each one worked, so an AI agent can rebuild the structure on **your** topic.

**Example output:** [What 55 viral AI reels have in common](https://minsungp.github.io/reel-radar/), an analysis of
55 reels (100.4M views) built with this tool. It links to each public reel and ships no third-party media.

Most "why did this go viral" advice is vibes. reel-radar makes the agent actually *look*: every cut, the first
12 frames, the spectrogram, the words with timestamps. It writes the numbers into a table you can build against.

**What you get**

- `scripts/board.py` turns a JSON list of videos into one self-contained `board.html`: each video's first 6 s on
  loop, a 6-frame strip across the whole thing, views, hook line, style. Grouped by visual style.
  `--stats` prints median views, views/followers and comments/likes per group.
- `scripts/ingest.sh` takes one video apart: 4 fps frames, one still per cut, contact sheets, word-timed transcript,
  loudness, spectrogram.
- `skill/` is a Claude Code skill (`/cop`) that runs the full method: ingest → look → ANATOMY → PATTERNS → SPEC → build → judge.
- `prompts/find-viral.md` is a read-only research prompt that gets any browser agent to collect the JSON list for a niche.

## Quickstart

```bash
git clone <this repo> reel-radar && cd reel-radar
examples/make-placeholder-videos.sh && python3 scripts/board.py examples/viral.example.json --videos examples/placeholder-videos && open board.html
scripts/ingest.sh "https://<a-video-you-want-to-study>" work/ref-1   # then, in Claude Code: /cop
```

Install the skill: `ln -s "$PWD/skill" ~/.claude/skills/cop && export REEL_RADAR_HOME="$PWD"`

Real use: run `prompts/find-viral.md` for your niche → save the JSON → download the videos to `downloads/`
(named `<id>.mp4`) → `python3 scripts/board.py data.json --videos downloads` → pick the cards you like → `/cop`.

## Requirements

- Python 3.8+ (stdlib only)
- `ffmpeg` + `ffprobe` (`brew install ffmpeg` / `sudo apt install ffmpeg`)
- `yt-dlp` for URL downloads (not needed for local files or `board.py --stats`)
- Optional transcript: `mlx-whisper` (Apple Silicon) or `openai-whisper`. Without either, ingest warns and skips the transcript.
- macOS and Linux. Run the tests: `python3 -m unittest discover -s tests`

## Ethics

Steal the skeleton, never the skin. Hook mechanics, pacing, scene grammar and CTA shape are structure; footage, voice,
script, music, logos and brand belong to someone else, so never reuse them. Respect each platform's terms of service,
download only for personal analysis, and never commit or redistribute downloaded videos (`.gitignore` blocks them).
This repo ships no third-party media; the example rows are fake placeholders. The report in `docs/` uses only
public numbers anyone can see on a reel (views, likes, comments, follower count, posting date) plus features we
measured ourselves (length, visual-change rate, speaking pace, spoken CTA). It links to each reel instead of copying it.

## Rename

The project name lives in this README's title only. The skill is called `cop`; change `name:` in `skill/SKILL.md` to rename it.

## License

MIT
