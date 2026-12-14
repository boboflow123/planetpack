#!/usr/bin/env python3
"""Build a narrowly scoped, pack-gated native reputation dialog theme.
No global GUI sprites, default fonts, server config or persisted data changed.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import hashlib, io, json, math, subprocess, urllib.request, zipfile
ROOT=Path(__file__).resolve().parent
OUT=Path("out");OUT.mkdir(exist_ok=True)
PACK_SHA="769da1bddebfb633007b87dff8533ba3b9640765"
URL="https://raw.githubusercontent.com/boboflow123/planetpack/main/PixelPickv40-Combined-Wildlife-HUD-TEST.zip"
def hash(b,alg="sha256"):return hashlib.new(alg,b).hexdigest()
base=Path("PixelPickv40-Combined-Wildlife-HUD-TEST.zip").read_bytes()
assert len(base)<=40_000_000 and hash(base,"sha1")==PACK_SHA
S=4
extra={}; providers=[]
def canvas(w,h):return Image.new("RGBA",(w*S,h*S))
def put(key,im,height=9,ascent=7):
    assert im.height==height*S
    # Keep full declared advance even for transparent edges.
    im.putpixel((im.width-1,im.height-1),(255,255,255,1))
    f=io.BytesIO();im.save(f,format="PNG")
    path=f"reputation_ui/glyph_{key}.png"
    extra["assets/pixelpick/textures/"+path]=f.getvalue()
    providers.append({"type":"bitmap","file":"pixelpick:"+path,"ascent":ascent,"height":height,"chars":[chr(0xe600+key)]})
font=ImageFont.truetype("DejaVuSans.ttf",28)
for key,label,w in [(0,"Feed",30),(1,"Rate Players",55),(2,"Leaderboard",59),(3,"Website",42)]:
    im=canvas(w,11);d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,im.width-2,im.height-2),radius=6,fill="#173039" if key==0 else "#171a20",outline="#69dce4" if key==0 else "#68717d",width=3)
    d.text((im.width/2,im.height/2),label,font=font,anchor="mm",fill="#69dce4" if key in (0,3) else "#e8ecf3")
    put(key,im,11,8)
im=canvas(220,9);d=ImageDraw.Draw(im);d.line((0,18,im.width-2,18),fill="#697381",width=3);put(4,im)
for key,fill in [(5,True),(6,False)]:
    im=canvas(9,9);d=ImageDraw.Draw(im)
    points=[(18+math.cos(-math.pi/2+i*math.pi/5)*(15 if i%2==0 else 6.5),18+math.sin(-math.pi/2+i*math.pi/5)*(15 if i%2==0 else 6.5)) for i in range(10)]
    d.polygon(points,fill="white" if fill else None,outline="white",width=3);put(key,im)
for key,up in [(7,True),(8,False)]:
    im=canvas(9,9);d=ImageDraw.Draw(im)
    pts=[(18,3),(33,17),(24,17),(24,32),(12,32),(12,17),(3,17)]
    if not up:pts=[(x,35-y) for x,y in pts]
    d.polygon(pts,fill="white");put(key,im)
im=canvas(9,9);d=ImageDraw.Draw(im)
d.rounded_rectangle((3,4,32,24),radius=5,outline="white",width=3)
d.line([(10,24),(10,32),(19,24)],fill="white",width=3);put(9,im)
fontpath="assets/pixelpick/font/reputation_ui.json"
extra[fontpath]=json.dumps({"providers":providers},ensure_ascii=True,separators=(",",":")).encode()
pack=OUT/"PixelPickv40-ReputationUI-TEST.zip"
with zipfile.ZipFile(io.BytesIO(base)) as a,zipfile.ZipFile(pack,"w",compression=zipfile.ZIP_DEFLATED) as z:
    assert a.testzip() is None
    names=a.namelist();assert len(set(names))==len(names)
    assert not set(names)&set(extra)
    for info in a.infolist():z.writestr(info,a.read(info))
    for path,data in extra.items():
        info=zipfile.ZipInfo(path,(2026,12,14,22,41,24))
        info.compress_type=zipfile.ZIP_DEFLATED
        info.create_system=3
        info.external_attr=25165824
        z.writestr(info,data)
with zipfile.ZipFile(io.BytesIO(base)) as a,zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())-set(a.namelist())==set(extra)
    assert all(a.read(n)==z.read(n) for n in a.namelist())
    for p in providers:
        image=Image.open(io.BytesIO(z.read("assets/pixelpick/textures/"+p["file"].split(":",1)[1])))
        assert image.height==p["height"]*S and image.width%S==0
        image.verify()

assert hash(pack.read_bytes(),"sha1")=="be911cbf1176aa2d68116d90d5d825f67f775004","Exact tested SHA-1 mismatch"
assert hash(pack.read_bytes())=="4598578312c6dc8271fd6e5821e955f2249f94cd8548e97af6b8f094beb56095","Exact tested SHA-256 mismatch"
print("PASS: exact previously tested resource pack reproduced")
