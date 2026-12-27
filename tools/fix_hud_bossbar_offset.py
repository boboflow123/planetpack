#!/usr/bin/env python3
"""v47 -> v48: keep the thirst droplets above the hunger bar when other boss bars are on screen.

BetterHud draws the HUD as boss bar text, and the client moves each boss bar 19 px lower than
the one above it. The text shader now removes that shift. Usage: fix.py in.zip out.zip"""
import sys, zipfile

OLD = "case 1:xGui = "
# The droplets' top edge is -49 and their bottom edge -40 when their boss bar is the first one.
NEW = "case 1:pos.y -= 19.0 * floor((pos.y + 49.5) / 19.0);xGui = "

src, out = sys.argv[1], sys.argv[2]
count = 0
with zipfile.ZipFile(src) as a, zipfile.ZipFile(out, "w") as b:
    for info in a.infolist():
        data = a.read(info)
        if info.filename.startswith("betterhud_") and info.filename.endswith("text.vsh"):
            text = data.decode()
            assert text.count(OLD) == 1, info.filename
            data = text.replace(OLD, NEW).encode()
            count += 1
            print("patched", info.filename)
        b.writestr(info, data)
assert count == 6, count
