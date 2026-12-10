#!/usr/bin/env python3
"""Source freshness gate: for a post going out on day D, every source must be dated D-1 or later.
Usage: freshness.py post.json   (needs post_date and sources[{url,date}])"""
import json, sys
from datetime import date, timedelta

def check(post):
    d = date.fromisoformat(post["post_date"])
    cutoff = d - timedelta(days=1)
    bad = []
    for s in post.get("sources", []):
        if not s.get("date"): bad.append(f"no date: {s.get('url')}"); continue
        sd = date.fromisoformat(s["date"])
        if sd < cutoff: bad.append(f"stale ({s['date']} < {cutoff}): {s['url']}")
    if not post.get("sources"): bad.append("no sources listed")
    return bad

if __name__ == "__main__":
    bad = check(json.load(open(sys.argv[1])))
    for b in bad: print("ERROR", b)
    print("freshness: FAIL" if bad else "freshness: ok")
    sys.exit(1 if bad else 0)
