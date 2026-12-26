#!/usr/bin/env python3
"""v45 -> v46: make the BetterHud 26.4 text shader match 26.4's pipeline defines. Usage: fix.py in.zip out.zip"""
import re, sys, zipfile
D = "betterhud_26_4/assets/minecraft/shaders/core/"
OLD = "#if !defined(IS_GUI) && !defined(IS_SEE_THROUGH)"
NEW = "#ifdef AFFECTED_BY_FOG_AND_LIGHT"
FINAL = """vec4 calculateFinalColor(vec4 color) {
#ifdef AFFECTED_BY_FOG_AND_LIGHT
color = apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart, FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, FogColor);
#endif
#ifdef OIT_ACCUMULATE
color = sampleColorForAccumulation(color);
#endif
return color;}"""
src, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(src) as a, zipfile.ZipFile(out, "w") as b:
    for info in a.infolist():
        data = a.read(info)
        if info.filename in (D + "text.vsh", D + "text.fsh"):
            text = data.decode()
            assert OLD in text
            text = text.replace(OLD, NEW)
            if info.filename.endswith("fsh"):
                text, n = re.subn(r"vec4 calculateFinalColor\(vec4 color\) \{.*?return color;\}", lambda m: FINAL, text, flags=re.S)
                assert n == 1
            data = text.encode()
        b.writestr(info, data)
