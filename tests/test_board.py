import json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(ROOT, "scripts", "board.py")
HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))

ROWS = [
    {"id": "t01", "group": "Style A", "url": "https://example.com/PLACEHOLDER", "account": "@test_account",
     "views": "1.2M", "likes": 1000, "comments": 250, "followers": 100000,
     "first_line": "Test hook <b>line</b>", "visual_style": "testsrc colour bars"},
    {"id": "t02", "group": "Style A", "url": "https://example.com/p2", "account": "@other",
     "views": 400000, "likes": 2000, "comments": 100, "followers": 200000},
    {"id": "t03", "group": "Style B", "url": "javascript:alert(1)", "account": "@no_video", "views": 10},
]


class StatsTest(unittest.TestCase):
    def test_stats(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "data.json")
        with open(p, "w") as f:
            json.dump(ROWS, f)
        out = subprocess.run([sys.executable, BOARD, p, "--stats"], capture_output=True, text=True, check=True).stdout
        self.assertIn("Style A", out)
        self.assertIn("Style B", out)
        self.assertIn("800K", out)  # median of 1.2M and 400K
        self.assertIn("7.00", out)  # median views/followers of 12.0 and 2.0
        self.assertIn("0.15", out)  # median comments/likes of 0.25 and 0.05
        shutil.rmtree(d)


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg/ffprobe not installed")
class BuildTest(unittest.TestCase):
    def test_board_has_card(self):
        d = tempfile.mkdtemp()
        vids = os.path.join(d, "videos")
        os.mkdir(vids)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-f", "lavfi",
                        "-i", "testsrc=size=270x480:rate=24:duration=2", "-pix_fmt", "yuv420p",
                        os.path.join(vids, "t01.mp4")], check=True)
        data = os.path.join(d, "data.json")
        with open(data, "w") as f:
            json.dump(ROWS, f)
        out = os.path.join(d, "board.html")
        r = subprocess.run([sys.executable, BOARD, data, "--videos", vids, "--out", out, "--title", "Test board"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(out, encoding="utf-8") as f:
            page = f.read()
        self.assertIn("<title>Test board</title>", page)
        self.assertIn("@test_account", page)
        self.assertIn("1.2M", page)
        self.assertIn("data:video/mp4;base64,", page)
        self.assertIn("data:image/jpeg;base64,", page)
        self.assertIn("Test hook &lt;b&gt;line&lt;/b&gt;", page)  # HTML-escaped
        self.assertIn("Style A", page)
        self.assertNotIn("@other", page)    # no video file -> no card
        self.assertNotIn("javascript:", page)
        self.assertIn("skip t02", r.stderr)
        shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
