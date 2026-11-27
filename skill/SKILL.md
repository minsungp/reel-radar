---
name: cop
description: Reverse-engineer why a viral short-form video (Reel/Short/TikTok) worked, then rebuild its structure on your own topic. Given reference URLs or local files, ingest them (frames, cuts, contact sheets, transcript, loudness, spectrogram), write a frame-by-frame ANATOMY, extract the shared PATTERNS, write a SPEC for your own video, build it and judge it. Use when the user says "cop", "/cop", "copy this reel's structure", "why did this go viral", or shares a short video and wants one like it.
---

# cop — reference → anatomy → re-engineered video

Steal the skeleton, never the skin. Copy structure: hook mechanics, pacing, scene grammar, sound-effect placement, CTA shape. Never reuse the creator's footage, voice, script, music, watermark or brand. Every video ships on your own topic in your own look.

Setup: `REEL_RADAR_HOME` = the repo checkout (it holds `scripts/` and `skill/templates/`). Needs ffmpeg, yt-dlp (for URLs), python3; whisper is optional.

## 0. Inputs
- One or more reference URLs (or local files), or an account handle → take its top 3–5 videos by views.
- The user's topic and voice. If missing, propose 3 topics that fit the reference skeleton, recommend one, ask the user to pick.
- Workspace: one folder per job, `ref-N/` per reference, `build/` for your own video.

## 1. Ingest (per reference)
```bash
"$REEL_RADAR_HOME/scripts/ingest.sh" "<url-or-file>" <workspace>/ref-1
```
Produces `ref.mp4`, `meta.txt`, `frames/` (4 fps), `cuts/` (one still per cut), `cuts.txt`, `sheet-*.jpg` (2 fps contact sheets, 15 s each), `audio.json` (word-timed transcript if whisper is installed), `loudness.txt`, `spectrogram.png`.
- Some platforms return `NA` for view counts. Read them off the page yourself and write them into `meta.txt` / ANATOMY.
- Login-only posts: `COP_COOKIES_FROM_BROWSER=chrome ingest.sh ...` (opt-in; uses your own session, personal analysis only).
- To find candidates first, use `prompts/find-viral.md` and turn the result into a taste board with `scripts/board.py`.

## 2. Look (mandatory — no analysis from captions alone)
Open every contact sheet and every still in `cuts/` with your image-reading tool. Step through the first 3 seconds frame by frame (`frames/0001–0012`). Open the spectrogram and line up bright vertical bands (sound-effect hits) with cuts and words. If you did not look at the frames, you may not write the anatomy.

## 3. Anatomy → `ref-N/ANATOMY.md`
Start from `skill/templates/ANATOMY.md`. One table per reference, measured not guessed: hook (0–3 s), format, scene list with timestamps, cut rhythm (count, mean/min/max shot length), animation grammar, typography, sound (voice, wpm, music, SFX inventory with timestamps), payoff and CTA, numbers, and 3–5 "why it went viral" bullets each tied to a timestamp.

With several references, write `PATTERNS.md` (`skill/templates/PATTERNS.md`): what is identical across all of them is the formula, what varies is free.

## 4. Re-engineer → `build/SPEC.md`
Map each reference beat to your beat: `ref beat → your scene → your VO line → your visual → SFX`. Keep rhythm (shot lengths within ±20%), hook mechanic, payoff timing and CTA shape. Change topic, words, visuals and palette. Show the user the spec and topic and get a go before spending anything on paid generation (TTS, image/video models).

## 5. Build
Use whatever stack the user already has (Remotion, After Effects, CapCut, screen recording, code-rendered HTML). Narration: your own voice or a licensed/synthetic voice you have the right to use. Add your own sound effects; never the reference's music or audio. Output `build/final.mp4`, 1080×1920, 30 fps, H.264 + AAC.

## 6. Judge (separate from the author)
- Contact sheets of your render at every beat: safe zone (keep key info out of the platform UI strips), clipped text, dead frames, SFX sync, loudness (`ffmpeg -af ebur128`, target about −14 LUFS).
- Side-by-side `build/compare.jpg`: reference beat vs your beat at matched timestamps. Rhythm should rhyme, pixels must not match.
- Have a fresh-context reviewer (another agent or model) score hook strength, clarity and taste 1–10 with reasons. Fix anything under 8.

## 7. Ship and learn
Posting is public, so the user decides. After 24 h / 72 h, write the numbers into `RESULTS.md` next to the references so the next run learns what transferred.

## Ethics and Don'ts
- No reuse of source footage, voice, script text, music, logo or watermark. Structure and technique only.
- Respect each platform's terms of service. Download only for personal analysis; don't redistribute downloaded videos or commit them to a repo.
- Don't impersonate the creator or imply their endorsement. Don't present a lookalike as theirs.
- No analysis without looking at frames.
- No "100% identical" claims; list the deviations.
