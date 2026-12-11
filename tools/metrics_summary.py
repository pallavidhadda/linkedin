#!/usr/bin/env python3
"""Turn a metrics log (CSV: date,title,tag,format,impressions,comments,reactions) into a short
"what's working" summary of at most ~8 lines. Feed ONLY this summary back into LLM context.
Usage: metrics_summary.py metrics.csv > whats-working.md"""
import csv, sys
from collections import defaultdict
from statistics import mean

rows = list(csv.DictReader(open(sys.argv[1])))
for r in rows:
    for k in ("impressions", "comments", "reactions"): r[k] = int(r.get(k) or 0)
if not rows: sys.exit("no rows")
print(f"# What's working ({len(rows)} posts)")
for key in ("format", "tag"):
    g = defaultdict(list)
    for r in rows: g[r[key]].append(r["impressions"])
    ranked = sorted(g.items(), key=lambda kv: -mean(kv[1]))
    print(f"- By {key}: " + "; ".join(f"{k} avg {mean(v):.0f} imp (n={len(v)})" for k, v in ranked))
best = max(rows, key=lambda r: r["impressions"]); worst = min(rows, key=lambda r: r["impressions"])
print(f"- Best: {best['title']} ({best['impressions']} imp, {best['comments']} comments)")
print(f"- Weakest: {worst['title']} ({worst['impressions']} imp)")
top_c = max(rows, key=lambda r: r["comments"])
print(f"- Most comments: {top_c['title']} ({top_c['comments']})")
