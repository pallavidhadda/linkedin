#!/usr/bin/env python3
"""One-shot mechanical gate for a finished post. Run after the LLM review pass, before Buffer.
Usage: run.py post.json [--out ../carousels] [--after ISO] [--taken a,b]
Does: lint -> freshness -> render -> next slot -> Notion row. Prints one JSON summary the cheap
model can paste into Buffer/Notion calls. Stops (exit 1) if lint or freshness fail."""
import argparse, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import lint, freshness, slots, notion_row
from datetime import datetime

ap = argparse.ArgumentParser(); ap.add_argument("post"); ap.add_argument("--out", default=os.path.join(here, "..", "carousels"))
ap.add_argument("--after"); ap.add_argument("--taken", default=""); a = ap.parse_args()
post = json.load(open(a.post))
if lint.main([a.post]) or freshness.check(post):
    print("\n".join("ERROR " + b for b in freshness.check(post))); sys.exit("fix and re-run (no LLM tokens needed to find these)")
subprocess.check_call([sys.executable, os.path.join(here, "render.py"), a.post, a.out])
after = datetime.fromisoformat(a.after).replace(tzinfo=slots.IST) if a.after else datetime.now(slots.IST)
nxt = slots.upcoming(after, [t for t in a.taken.split(",") if t], 1)[0]
print(json.dumps({"next_slot": nxt.isoformat(), "notion_row": notion_row.row(post), "caption": post["caption"], "alt_text": post.get("alt_text", "")}, indent=2))
