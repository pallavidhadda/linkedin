import json, os, subprocess, sys, tempfile, unittest
from datetime import datetime
T = os.path.join(os.path.dirname(__file__), "..", "tools"); sys.path.insert(0, T)
import lint, freshness, slots
EX = os.path.join(os.path.dirname(__file__), "example-post.json")

class Tools(unittest.TestCase):
    def test_lint_catches(self):
        e, _ = lint.lint("This — is robust. It's not a tool, it's a mindset. #a #b #c #d")
        self.assertGreaterEqual(len(e), 4)
    def test_lint_clean(self):
        self.assertEqual(lint.lint(json.load(open(EX))["caption"])[0], [])
    def test_freshness(self):
        p = json.load(open(EX)); self.assertEqual(freshness.check(p), [])
        p["sources"][0]["date"] = "2026-12-01"; self.assertEqual(len(freshness.check(p)), 1)
    def test_slots_skip_taken_and_sunday(self):
        after = datetime(2026, 12, 10, 20, 0, tzinfo=slots.IST)  # Thursday evening
        s = slots.upcoming(after, ["2026-12-11T15:52"], 2)
        self.assertEqual(s[0].strftime("%a %H:%M"), "Sat 11:13")
        self.assertEqual(s[1].strftime("%a %H:%M"), "Mon 22:58")
    def test_run_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, os.path.join(T, "run.py"), EX, "--out", d, "--after", "2026-12-10T20:00"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue(os.path.exists(os.path.join(d, "example.png")))
if __name__ == "__main__": unittest.main()
