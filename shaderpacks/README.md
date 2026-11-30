# PixelPick BSL Planet Shader — working v2.2.0

**Status:** User-confirmed working in Minecraft 26.3 + Iris on Nov 30, 2026.

This directory records the client-side BSL shader repair that renders in the six existing planet worlds. It is **not** a server resource pack and is **not** automatically distributed by ForceResourcepacks.

### Installable shader archive

**Filename:** `PixelPick-BSL-PlanetShader-Repair-v2.2.0.zip`

**SHA-256 of tested ZIP:** `5c828ac669dd7af3fc9706bd0e5fce33d0b781c9aa7768d1aab0280530c637be`

The tested binary ZIP was supplied separately as a ChatGPT download. GitHub currently contains the **source builder and version record**, not the binary shader archive. Don't mistake the source script for an Iris-installable pack.

### Rebuilding the tested content

Use Python 3 and the original custom PixelPick Heaven/space BSL base ZIP (`BSL-Heavens-Starry-v15-TheSolarSystem-360Stars-SHADER-ONLY-FIXED.zip`), then run:

```sh
python shaderpacks/build-bsl-planetshader-v2.2.0.py \
  path/to/BSL-Heavens-Starry-v15-TheSolarSystem-360Stars-SHADER-ONLY-FIXED.zip \
  PixelPick-BSL-PlanetShader-Repair-v2.2.0.zip
```

Rebuild validation compared **all 1,246 decompressed ZIP entries** against the installed, user-confirmed v2.2.0 ZIP with no differences. The ZIP byte hash may differ because Python writes new ZIP entry timestamps. The custom base file is an input and is not stored in this repository.

### Planet atmospheres (daytime)

| Planet | Sky RGB | Sky color | Fog RGB |
| --- | --- | --- | --- |
| Mercury | 154,238,194 | `#9AEEC2` | 211,252,228 |
| Venus | 255,185,226 | `#FFB9E2` | 255,224,243 |
| Mars | 255,171,158 | `#FFAB9E` | 255,214,207 |
| Jupiter | 203,176,255 | `#CBB0FF` | 231,218,255 |
| Saturn | 255,228,179 | `#FFE4B3` | 255,242,216 |
| Sun | 255,244,161 | `#FFF4A1` | 255,249,211 |

### Preservation and scope

- Uses the existing **Heaven I BSL shader programs** as templates, adding six planet-specific shader program directories and `dimension.properties` mappings.
- Retains the previously working Heaven sky/fog rendering code; the failed experimental planet-only fog and sky functions are **not** included.
- Leaves the original Earth, Heavens, Infernos, and solar-space program source unchanged.
- Does **not** edit `Mercury.zip`, `Venus.zip`, `Mars.zip`, `Jupiter.zip`, `Saturn.zip`, `Sun.zip`, or the `PLANET-SKY-HASHES.md` in the repository root. Existing ForceResourcepacks URLs/hashes remain valid.
- Does not modify any saved worlds, chunks, structures, or player builds.

### Client use

Copy the installable v2.2.0 shader ZIP into the **client** `shaderpacks/` folder and choose it in Iris. Do not place it in server `plugins/`, `datapacks/`, or ForceResourcepacks.

The earlier safe-fallback ZIP is a separate diagnostic artifact, **not** the working release being recorded here.
