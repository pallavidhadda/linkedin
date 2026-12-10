#!/usr/bin/env python3
"""Deterministic voice lint for Pal's LinkedIn posts and slide text.
Usage: lint.py post.json   (checks caption + slide text)   or   lint.py --text "..."
Exit 1 on any ERROR. Replaces the mechanical half of the review checklist.
The judgment half (sounds like Pal, specificity, POV) stays with the LLM reviewer."""
import json, re, sys

BANNED = ["delve", "leverage", "unlock", "landscape", "game-changer", "game changer",
          "seamless", "robust", "tapestry", "crucial", "navigate", "ecosystem", "journey",
          "in today's fast-paced world", "it's worth noting", "my read",
          "the interesting part is", "dive into", "deep dive", "supercharge", "elevate"]
APOLOGETIC = ["i haven't built", "i'm a designer", "i am a designer", "as an outsider",
              "reading not experience", "notes from one article", "only a guess",
              "just a guess", "i'm just a", "i'm only"]
BAIT = ["agree?", "thoughts?", "what do you think?"]
CONTRAST = re.compile(r"\b(it'?s|this is|that'?s) not (just )?[^.,;:\n]{1,40}[,;:.]? (it'?s|but|it is)\b", re.I)
HEDGES = ["my guess", "i think", "maybe", "perhaps", "probably", "i suspect"]

def lint(text, kind="caption"):
    errs, warns = [], []
    low = text.lower()
    n = sum(text.count(c) for c in "—–")
    if n: errs.append(f"{n} em/en dash(es)")
    for w in BANNED:
        if re.search(r"\b" + re.escape(w) + r"\b", low): errs.append(f"banned word: {w}")
    for w in APOLOGETIC:
        if w in low: errs.append(f"apologetic line: {w}")
    for w in BAIT:
        if w in low: errs.append(f"engagement bait: {w}")
    if CONTRAST.search(text): errs.append("'it's not X, it's Y' contrast")
    h = sum(low.count(x) for x in HEDGES)
    if h > 1: errs.append(f"{h} hedges (max 1 per post)")
    if kind == "caption":
        tags = re.findall(r"(?<!\w)#\w+", text)
        if len(tags) > 3: errs.append(f"{len(tags)} hashtags (max 3)")
        if re.search(r"https?://", text) and not re.search(r"(?i)source", text):
            warns.append("link without a 'Source' label (free plan: source at end of body)")
        first = text.strip().split("\n")[0]
        if len(first) > 210: warns.append(f"first line {len(first)} chars (hook must fit before see-more, ~210)")
        if not 600 <= len(text) <= 1300: warns.append(f"length {len(text)} chars (target 600-1300)")
        if re.search(r"[\U0001F300-\U0001FAFF]", text): warns.append("emoji present")
    else:  # slide
        if len(text.split()) > 24: warns.append(f"slide has {len(text.split())} words (aim under 20)")
    return errs, warns

def texts(post):
    yield "caption", post.get("caption", "")
    for i, s in enumerate(post.get("slides", []), 1):
        yield f"slide {i}", " ".join(str(v) for k, v in s.items() if k in ("title", "body", "text", "big", "small"))
    if post.get("alt_text"): yield "alt", post["alt_text"]

def main(argv):
    if argv[:1] == ["--text"]:
        items = [("text", argv[1])]
    else:
        items = list(texts(json.load(open(argv[0]))))
    bad = 0
    for name, t in items:
        e, w = lint(t, "caption" if name in ("caption", "text") else "slide")
        for m in e: print(f"ERROR [{name}] {m}"); bad += 1
        for m in w: print(f"warn  [{name}] {m}")
    print("lint: FAIL" if bad else "lint: ok")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
