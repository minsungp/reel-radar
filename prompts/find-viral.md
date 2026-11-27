# Find viral videos in a niche (read-only research prompt)

Paste this into any agent that can browse (Claude Code with a browser tool, a Chrome agent, Perplexity, a
human intern). Fill in the `{{…}}` slots. It only *reads* public pages.

---

You are researching short-form video (Instagram Reels / TikTok / YouTube Shorts) in this niche: **{{NICHE}}**.

**Rules**
- Read-only. Do not like, follow, comment, DM, post, subscribe or change any setting. Do not log in
  as anyone unless I already have a session open for you.
- Only public pages. Stop at login walls or captchas and tell me; don't try to get around them.
- Respect the platform's terms of service and rate limits. Browse like a person: no bulk scraping, no
  more than ~{{N_PAGES, e.g. 60}} page loads.
- Don't invent numbers. If a number isn't visible, use `null`.

**Task**
1. Find about {{N, e.g. 30}} videos in the niche that got at least {{MIN_VIEWS, e.g. 300K}} views within
   the last {{WINDOW, e.g. 6 months}}. Mix big and small accounts. Small accounts that beat their follower
   count are the most interesting. Sources: the platform's search / hashtags, the top of 5–10 accounts you
   find, and "related" suggestions.
2. For each video, open it and record the fields below.
3. Put videos into groups by **visual style** (e.g. "dark UI + counters", "face + screen recording",
   "faceless motion graphics", "clay 3D characters"). Use 3–7 groups. Put the group name in `group`.

**Output**: one JSON array, nothing else. One object per video:

```json
[
  {
    "url": "https://… (permalink of the video)",
    "account": "@handle",
    "views": 123456,
    "likes": 4567,
    "comments": 89,
    "followers": 25000,
    "first_line": "the first sentence spoken or shown on screen, verbatim",
    "visual_style": "one sentence: background, palette, layout, motion",
    "group": "style group name"
  }
]
```

Numbers are plain integers (turn "1.2M" into 1200000). `first_line` is exactly what the video says or
shows in its first 3 seconds. Then, below the JSON, list in 3 bullets what the top 5 videos have in
common.

---

Next: save the JSON as `data.json`, download the videos you want to study into a folder
(`yt-dlp -o 'downloads/%(id)s.%(ext)s' <url>`, personal analysis only), name each file after the
row's `id` (or set `file`), then `python3 scripts/board.py data.json --videos downloads`.
