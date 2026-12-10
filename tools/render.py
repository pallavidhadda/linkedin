#!/usr/bin/env python3
"""Render slides from templates/themes.json. No LLM needed.
Usage: render.py post.json outdir
post.json: theme, slides[{kicker?, title, body?}], format ("single image" -> 1 PNG, "carousel" -> PDF + cover PNG thumb)
Output: <slug>.png (single) or <slug>-carousel.pdf + <slug>-thumb.png. 1080x1350 (4:5)."""
import json, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H, M = 1080, 1350, 90
FONTS = {"bold": "/usr/share/fonts/opentype/inter/Inter-Bold.otf", "reg": "/usr/share/fonts/opentype/inter/Inter-Regular.otf"}

def font(kind, size):
    try: return ImageFont.truetype(FONTS[kind], size)
    except OSError: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if kind == "bold" else ""), size)

def wrap(draw, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + ([cur] if cur else [])

def slide(s, th, idx, total):
    im = Image.new("RGB", (W, H), th["bg"]); d = ImageDraw.Draw(im)
    y = M
    if s.get("kicker"):
        d.text((M, y), s["kicker"].upper(), font=font("bold", 30), fill=th["accent"]); y += 90
    size = 84 if len(s["title"]) < 60 else 64
    ft = font("bold", size)
    for ln in wrap(d, s["title"], ft, W - 2 * M):
        d.text((M, y), ln, font=ft, fill=th["fg"]); y += int(size * 1.18)
    d.rectangle([M, y + 20, M + 120, y + 28], fill=th["accent"]); y += 80
    if s.get("body"):
        fb = font("reg", 42)
        for ln in wrap(d, s["body"], fb, W - 2 * M):
            d.text((M, y), ln, font=fb, fill=th["fg"]); y += 62
    if total > 1: d.text((M, H - 90), f"{idx}/{total}", font=font("reg", 28), fill=th["muted"])
    return im

def main(post_path, outdir):
    p = json.load(open(post_path))
    th = json.load(open(os.path.join(os.path.dirname(__file__), "templates", "themes.json")))[p["theme"]]
    os.makedirs(outdir, exist_ok=True)
    slides = [slide(s, th, i, len(p["slides"])) for i, s in enumerate(p["slides"], 1)]
    slug = p["slug"]
    if p.get("format", "single image") == "single image":
        out = os.path.join(outdir, f"{slug}.png"); slides[0].save(out); print(out)
    else:
        pdf = os.path.join(outdir, f"{slug}-carousel.pdf")
        slides[0].save(pdf, save_all=True, append_images=slides[1:], resolution=100)
        thumb = os.path.join(outdir, f"{slug}-thumb.png"); slides[0].save(thumb); print(pdf); print(thumb)

if __name__ == "__main__":
    main(*sys.argv[1:3])
