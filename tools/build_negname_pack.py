#!/usr/bin/env python3
"""v45 + negative-reputation name glyphs (uniform font, colour baked) in the default font.
usage: build_negname_pack.py BASE.zip unifont.zip COLORS.txt OUT.zip
Glyph order and code points must match AngelGlow NativeNegativeNames (CHARS, BASE=U+E900)."""
import io, json, sys, zipfile
from PIL import Image

CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_."
BASE = 0xE900
base, unifont, colors_file, out = sys.argv[1:]
colors = [int(x, 16) for x in open(colors_file).read().split()]

glyphs = {}
with zipfile.ZipFile(unifont) as z:
    for name in z.namelist():
        if name.endswith(".hex"):
            for line in z.read(name).decode("ascii").splitlines():
                code, bits = line.split(":")
                if chr(int(code, 16)) in CHARS and len(bits) == 32:
                    glyphs[chr(int(code, 16))] = [int(bits[i:i+2], 16) for i in range(0, 32, 2)]
assert set(glyphs) == set(CHARS), "missing unifont glyphs"

atlas = Image.new("RGBA", (len(CHARS) * 8, len(colors) * 16), (0, 0, 0, 0))
px = atlas.load()
for row, rgb in enumerate(colors):
    for col, ch in enumerate(CHARS):
        rows = glyphs[ch]
        used = 0
        for bits in rows:
            used |= bits
        shift = 8 - used.bit_length()  # trim blank left columns, as the unihex provider does
        for y, bits in enumerate(rows):
            for x in range(8):
                if (bits << shift) & (0x80 >> x):
                    px[col * 8 + x, row * 16 + y] = (rgb >> 16 & 255, rgb >> 8 & 255, rgb & 255, 255)
png = io.BytesIO()
atlas.save(png, "PNG")

font = {"providers": [{
    "type": "bitmap", "file": "pixelpick:font/negname.png", "height": 8, "ascent": 7,
    "chars": ["".join(chr(BASE + r * len(CHARS) + c) for c in range(len(CHARS))) for r in range(len(colors))]}]}

with zipfile.ZipFile(base) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
    new = {"assets/minecraft/font/default.json": json.dumps(font).encode(),
           "assets/pixelpick/textures/font/negname.png": png.getvalue()}
    assert not set(new) & set(src.namelist()), "base pack already has these files; merge instead"
    for info in src.infolist():
        dst.writestr(info, src.read(info))
    for name, data in new.items():
        dst.writestr(zipfile.ZipInfo(name, (2026, 12, 26, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
