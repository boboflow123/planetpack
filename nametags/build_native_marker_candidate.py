"""Build an unpublished font-only prototype on the exact Lagless v40 pack.

The dedicated font is not selected by the current plain-text AngelGlow candidate.
No vanilla font, HUD shader, model, or pack metadata is modified.
"""
import argparse
import hashlib
import json
import struct
import zipfile
import zlib
from pathlib import Path

BASE_SHA1 = "769da1bddebfb633007b87dff8533ba3b9640765"
FONT = "assets/pixelpick/font/negative_reputation.json"
TEXTURE = "assets/pixelpick/textures/font/negative_reputation.png"
# White, tintable pixel-art glyph; dark red is supplied by the text component.
PIXELS = (
    "..####..",
    ".######.",
    "########",
    "##.##.##",
    "###..###",
    ".######.",
    "..#.#.#.",
    "..#####.",
)
def sha1(data):
    return hashlib.sha1(data).hexdigest()
def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
def png():
    assert len(PIXELS) == 8 and all(len(row) == 8 for row in PIXELS)
    rows = b"".join(b"\x00" + b"".join(b"\xff\xff\xff\xff" if x == "#" else b"\x00\x00\x00\x00" for x in row) for row in PIXELS)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")
def build(base, out):
    assert base.resolve() != out.resolve(), "Do not replace the pinned pack"
    assert sha1(base.read_bytes()) == BASE_SHA1, "Unexpected active-pack baseline"
    font = {"providers": [{"type":"bitmap","file":"pixelpick:font/negative_reputation.png","ascent":7,"height":8,"chars":["\u2620"]}]}
    added = {FONT: (json.dumps(font, ensure_ascii=True, indent=2)+"\n").encode(), TEXTURE: png()}
    with zipfile.ZipFile(base) as src, zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        assert src.testzip() is None and len(src.namelist()) == len(set(src.namelist()))
        assert not any(n in src.namelist() for n in added), "Existing font/texture conflict"
        dst.comment = src.comment
        for entry in src.infolist():
            dst.writestr(entry, src.read(entry))
        for name, data in added.items():
            info = zipfile.ZipInfo(name, (2026, 12, 14, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            dst.writestr(info, data)
    with zipfile.ZipFile(base) as src, zipfile.ZipFile(out) as dst:
        assert dst.testzip() is None
        assert set(dst.namelist()) - set(src.namelist()) == set(added)
        assert all(src.read(n) == dst.read(n) for n in src.namelist())
        assert json.loads(dst.read(FONT)) == font
        assert dst.read(TEXTURE)[:8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack(">II", dst.read(TEXTURE)[16:24]) == (8, 8)
    print("PASS: pinned v40, two isolated assets added, all existing entries byte-identical")
    print("SHA-1", sha1(out.read_bytes()))
    print("SHA-256", hashlib.sha256(out.read_bytes()).hexdigest())

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("base", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    build(args.base, args.output)
