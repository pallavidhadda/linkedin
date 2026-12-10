#!/usr/bin/env python3
"""Next Buffer queue slot lookup (IST) so the run does not spend LLM calls on date math.
Slots mirror Buffer's posting schedule (edit SLOTS if Pal changes it in Buffer).
Usage: slots.py [--after 2026-12-10T20:00] [--taken 2026-12-11T15:52,...] [--n 3]
Print the next N free slots, skipping times already taken by queued posts."""
import argparse
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
SLOTS = {0: "22:58", 1: "22:42", 2: "14:19", 3: "15:17", 4: "15:52", 5: "11:13"}  # Mon=0

def upcoming(after, taken=(), n=3):
    taken = {t[:16] for t in taken}
    out, day = [], after.replace(hour=0, minute=0, second=0, microsecond=0)
    while len(out) < n:
        hhmm = SLOTS.get(day.weekday())
        if hhmm:
            h, m = map(int, hhmm.split(":"))
            t = day.replace(hour=h, minute=m)
            if t > after and t.strftime("%Y-%m-%dT%H:%M") not in taken: out.append(t)
        day += timedelta(days=1)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--after"); ap.add_argument("--taken", default=""); ap.add_argument("--n", type=int, default=3)
    a = ap.parse_args()
    after = datetime.fromisoformat(a.after).replace(tzinfo=IST) if a.after else datetime.now(IST)
    for t in upcoming(after, [x for x in a.taken.split(",") if x], a.n):
        print(t.strftime("%a %Y-%m-%d %H:%M IST"), t.isoformat())
