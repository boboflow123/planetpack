#!/usr/bin/env python3
"""Rebuild PixelPick's tested v2.2 planet shader from its custom BSL Heaven base.

Run:
  python build-bsl-planetshader-v2.2.0.py \
    BSL-Heavens-Starry-v15-TheSolarSystem-360Stars-SHADER-ONLY-FIXED.zip \
    PixelPick-BSL-PlanetShader-Repair-v2.2.0.zip
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse, hashlib

RGB = {
    "mercury": ((154, 238, 194), (211, 252, 228)),
    "venus": ((255, 185, 226), (255, 224, 243)),
    "mars": ((255, 171, 158), (255, 214, 207)),
    "jupiter": ((203, 176, 255), (231, 218, 255)),
    "saturn": ((255, 228, 179), (255, 242, 216)),
    "sun": ((255, 244, 161), (255, 249, 211)),
}

def shader_colors(original):
    insert = [
        "// PixelPick: planet-specific BSL atmosphere, selected by Iris custom dimension mapping.",
        "// Matches the bright vanilla data pack; normal Overworld/Heavens/Infernos remain unchanged.",
        "#ifdef PIXELPICK_PLANET",
    ]
    for index, (planet, (sky, fog)) in enumerate(RGB.items()):
        insert.append(("#if" if index == 0 else "#elif") + f" defined(PIXELPICK_PLANET_{planet.upper()})")
        for kind, rgb in (("sky", sky), ("fog", fog)):
            insert.append(f"vec3 {kind}ColSqrt = vec3({float(rgb[0]):.1f}, {float(rgb[1]):.1f}, {float(rgb[2]):.1f}) / 255.0;")
    insert.extend([
        "#else",
        "vec3 skyColSqrt = vec3(0.66,0.8,1.0);",
        "vec3 fogColSqrt = vec3(0.75,0.83,1.0);",
        "#endif",
        "vec3 skyCol = skyColSqrt * skyColSqrt;",
        "vec3 fogCol = fogColSqrt * fogColSqrt;",
        "#elif defined(HEAVEN)",
    ])
    prefix = "// Iris does not reliably expose the custom dimension visual colors to shaderpacks.\n"
    assert original.count(prefix) == 1 and original.count("#ifdef HEAVEN\n") == 1
    original = original.replace(prefix, prefix + "\n".join(insert[:2]) + "\n", 1)
    return original.replace("#ifdef HEAVEN\n", "\n".join(insert[2:]) + "\n", 1)

def build(base, output):
    with ZipFile(base) as z:
        original = {i.filename: z.read(i.filename) for i in z.infolist() if not i.is_dir()}
    assert original["shaders/lib/color/skyColor.glsl"].startswith(b"// PixelPick: hardcoded Heaven dimension atmosphere colors.")
    patched = dict(original)
    patched["shaders/lib/color/skyColor.glsl"] = shader_colors(original["shaders/lib/color/skyColor.glsl"].decode()).encode()
    dimensions = original["shaders/dimension.properties"].decode().rstrip()
    for planet in RGB:
        dimensions += f"\n\ndimension.worldPlanet{planet.capitalize()} = minecraft:{planet} pixelpick:{planet} planets:{planet}"
    patched["shaders/dimension.properties"] = (dimensions + "\n").encode()
    opts = original["shaders/shaders.properties"].decode().rstrip()
    heaven = [ln for ln in opts.splitlines() if ln.startswith("program.worldHeaven1/")]
    assert len(heaven) == 8
    opts += "\n\n# Planet folders use the already-tested Heaven 1 BSL rendering and options.\n"
    for planet in RGB:
        opts += "\n".join(x.replace("worldHeaven1", "worldPlanet" + planet.capitalize()) for x in heaven) + "\n"
    patched["shaders/shaders.properties"] = opts.encode()
    wrappers = sorted(x for x in original if x.startswith("shaders/worldHeaven1/"))
    assert len(wrappers) >= 60
    for planet in RGB:
        for src in wrappers:
            dst = src.replace("shaders/worldHeaven1/", "shaders/worldPlanet" + planet.capitalize() + "/", 1)
            data = original[src]
            if src.endswith((".fsh", ".vsh", ".csh", ".glsl")):
                txt = data.decode()
                assert txt.count("#define HEAVEN_LAYER_1") == 1
                data = txt.replace("#define HEAVEN_LAYER_1", "#define HEAVEN_LAYER_1\n#define PIXELPICK_PLANET\n#define PIXELPICK_PLANET_" + planet.upper(), 1).encode()
            patched[dst] = data
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=8) as z:
        for filename, data in sorted(patched.items()):
            z.writestr(filename, data)
    with ZipFile(output) as z:
        assert z.testzip() is None
    print("Built:", output, "SHA256:", hashlib.sha256(Path(output).read_bytes()).hexdigest())
    print("ZIP timestamps may change the archive hash; decompressed content is preserved.")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("base", type=Path, help="Previous working custom Heaven+space BSL shader ZIP")
    p.add_argument("output", type=Path, help="Destination Iris shaderpack ZIP")
    args = p.parse_args()
    build(args.base, args.output)
