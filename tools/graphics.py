# -*- coding: utf-8 -*-
"""Redraw the collection's sprite labels (PLAY, SCROLL, ...) in Hebrew,
in the same flat-yellow anti-aliased style, using the label's own palette."""
import pathlib, struct
from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display
import labels

FONT_CANDIDATES = ["C:/Windows/Fonts/gishabd.ttf", "C:/Windows/Fonts/arialbd.ttf",
                   "C:/Windows/Fonts/tahomabd.ttf"]
FONT = next(f for f in FONT_CANDIDATES if pathlib.Path(f).exists())

# rom offset of tiles, width, Hebrew text, alignment
LABELS = [
    (0x6AEB0, 40, "שחק", "left"),
    (0x6B020, 64, "גלילה", "left"),
    (0x6B250, 104, "מסך מלא", "left"),
    (0x6B5D0, 48, "טיפים", "left"),
    (0x6B780, 96, "הגדרות", "left"),
]

def lum(c): return c[0] * 3 + c[1] * 6 + c[2]

def ramp(rom, off):
    """Palette indices used by the original label, ordered dark -> bright."""
    w = next(l[1] for l in LABELS if l[0] == off)
    img = labels.decode(rom, off, w)
    used = sorted({p for row in img for p in row if p})
    pal = labels.palette(rom, off - 0x20)
    counts = {p: sum(row.count(p) for row in img) for p in used}
    main = max(counts, key=counts.get)
    edge = sorted((p for p in used if p != main and lum(pal[p]) < lum(pal[main])), key=lambda p: lum(pal[p]))
    return edge, main

def render(text, w, h=13, size=None):
    vis = get_display(text)
    for sz in range(size or 18, 6, -1):
        f = ImageFont.truetype(FONT, sz * 4)
        im = Image.new("L", (w * 4 + 64, 16 * 4 + 64), 0)
        d = ImageDraw.Draw(im)
        d.text((8, 0), vis, font=f, fill=255)
        bb = im.getbbox()
        if not bb: continue
        im = im.crop(bb)
        tw, th = im.size
        if th / 4 <= h and tw / 4 <= w - 1:
            return im.resize((max(1, round(tw / 4)), max(1, round(th / 4))), Image.LANCZOS)
    raise ValueError("does not fit: " + text)

def apply_press_start(rom):
    off, w = 0x6A150, 112
    glyph = render("לחצו START", w)
    gw, gh = glyph.size
    x0, y0 = (w - gw) // 2, max(0, (13 - gh) // 2)
    img = [[0] * w for _ in range(16)]
    for y in range(gh):
        for x in range(gw):
            c = glyph.getpixel((x, y))
            if c >= 24: img[y0 + y][x0 + x] = max(1, min(15, round(c / 17)))
    data = labels.encode(img, bpp=8)
    rom[off:off + len(data)] = data

def apply(rom, alloc):
    apply_press_start(rom)
    for off, w, text, align in LABELS:
        edge, main = ramp(rom, off)
        desc = any(ch in text for ch in "קךןףץ")
        glyph = render(text, w, h=16 if desc else 13)
        gw, gh = glyph.size
        x0 = 0 if align == "left" else (w - gw) // 2
        y0 = 0 if desc else max(0, (13 - gh) // 2)
        img = [[0] * w for _ in range(16)]
        levels = edge + [main]
        for y in range(gh):
            for x in range(gw):
                c = glyph.getpixel((x, y))
                if c < 40: continue
                k = min(len(levels) - 1, int(c / 256 * len(levels) + 0.35))
                img[y0 + y][x0 + x] = levels[k]
        data = labels.encode(img)
        rom[off:off + len(data)] = data

if __name__ == "__main__":
    import sys
    rom = bytearray(open(sys.argv[1], "rb").read())
    apply(rom, None)
    out = Image.new("RGB", (420, 5 * 70))
    for i, (off, w, t, a) in enumerate(LABELS):
        img = labels.decode(rom, off, w); pal = labels.palette(rom, off - 0x20)
        im = Image.new("RGB", (w, 16), (60, 0, 60))
        for y in range(16):
            for x in range(w):
                if img[y][x]: im.putpixel((x, y), pal[img[y][x]])
        out.paste(im.resize((w * 4, 64), Image.NEAREST), (0, i * 70))
    out.save(sys.argv[2])
