#!/usr/bin/env python3
"""Generate the classic Minecraft Java 64x32 Steve model and UVs for SM64."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
skin = Image.open(ROOT / "assets/steve/steve_skin.png").convert("RGBA")
if skin.size != (64, 32):
    raise SystemExit(f"Expected 64x32 classic skin, got {skin.size}")

def rgba16(px):
    r, g, b, a = px
    return ((r >> 3) << 11) | ((g >> 3) << 6) | ((b >> 3) << 1) | (a >> 7)

tex = [rgba16(skin.getpixel((x, y))) for y in range(32) for x in range(64)]
with (ROOT / "actors/steve/skin_texture.inc.c").open("w") as f:
    f.write("/* Generated from assets/steve/steve_skin.png; N64 RGBA16. */\\n")
    f.write("static const u16 steve_skin_texture[64 * 32] = {\\n")
    for i in range(0, len(tex), 16):
        f.write("    " + ", ".join(f"0x{v:04X}" for v in tex[i:i+16]) + ",\\n")
    f.write("};\\n")

# Exact ModelPart.Cube definitions and pivots from the HTML Minecraft rig.
# Each tuple is width, height, depth, atlas U, atlas V, inflate, Y origin, X offset.
PARTS = {
    "head": [
        (8, 8, 8, 0, 0, 0, 0, 0),
        (8, 8, 8, 32, 0, .5, 0, 0),
    ],
    "body": [
        (8, 12, 4, 16, 16, 0, -12, 0),
        (8, 12, 4, 16, 32, .25, -12, 0),
    ],
    "right_arm": [
        (4, 12, 4, 40, 16, 0, -10, -1),
        (4, 12, 4, 40, 32, .25, -10, -1),
    ],
    "left_arm": [
        (4, 12, 4, 32, 48, 0, -10, 1),
        (4, 12, 4, 48, 48, .25, -10, 1),
    ],
    "right_leg": [
        (4, 12, 4, 0, 16, 0, -12, 0),
        (4, 12, 4, 0, 32, .25, -12, 0),
    ],
    "left_leg": [
        (4, 12, 4, 16, 48, 0, -12, 0),
        (4, 12, 4, 0, 48, .25, -12, 0),
    ],
}

def cube_vertices(w, h, d, u, v, inflate, y0, xo):
    X, Z = w / 2 + inflate, d / 2 + inflate
    A, B = y0 - inflate, y0 + h + inflate
    faces = [
        ([(-X,A,Z),(X,A,Z),(X,B,Z),(-X,B,Z)], u+d, v+d, w, h),
        ([(X,A,-Z),(-X,A,-Z),(-X,B,-Z),(X,B,-Z)], u+2*d+w, v+d, w, h),
        ([(-X,A,-Z),(-X,A,Z),(-X,B,Z),(-X,B,-Z)], u, v+d, d, h),
        ([(X,A,Z),(X,A,-Z),(X,B,-Z),(X,B,Z)], u+d+w, v+d, d, h),
        ([(-X,B,Z),(X,B,Z),(X,B,-Z),(-X,B,-Z)], u+d, v, w, d),
        ([(-X,A,-Z),(X,A,-Z),(X,A,Z),(-X,A,Z)], u+d+w, v, w, d),
    ]
    verts = []
    for corners, rx, ry, rw, rh in faces:
        uv = [(rx, ry+rh), (rx+rw, ry+rh), (rx+rw, ry), (rx, ry)]
        for i in (0, 1, 2, 0, 2, 3):
            x, y, z = corners[i]
            s, t = uv[i]
            # Minecraft model coordinates -> SM64: 8 units per skin pixel,
            # Y is inverted and front (-Z) becomes SM64 front (+Z).
            verts.append((round((x+xo)*8), round(-y*8), round(-z*8), round(s*32), round(t*32)))
    return verts

out = ROOT / "actors/steve/model_geometry.inc.c"
with out.open("w") as f:
    f.write("/* Generated exact Minecraft Steve ModelPart cubes and classic skin UVs. */\\n")
    for name, cubes in PARTS.items():
        for ci, cube in enumerate(cubes):
            verts = cube_vertices(*cube)
            f.write(f"static const Vtx steve_{name}_vtx_{ci}[36] = {{\\n")
            for x, y, z, s, t in verts:
                f.write(f"    {{{{{{{x}, {y}, {z}}}, 0, {{{s}, {t}}}, {{255,255,255,255}}}}}},\\n")
            f.write("};\\n")
        f.write(f"const Gfx steve_{name}_dl[] = {{\\n")
        f.write("    gsDPLoadTextureBlock(steve_skin_texture, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_WRAP | G_TX_NOMIRROR, G_TX_WRAP | G_TX_NOMIRROR, 6, 5, G_TX_NOLOD, G_TX_NOLOD),\\n")
        for ci in range(len(cubes)):
            f.write(f"    gsSPVertex(steve_{name}_vtx_{ci}, 36, 0),\\n")
            for i in range(0, 36, 6):
                f.write(f"    gsSP2Triangles({i}, {i+1}, {i+2}, 0, {i+3}, {i+4}, {i+5}, 0),\\n")
        f.write("    gsSPEndDisplayList(),\\n};\\n")
print(f"Generated exact Steve model geometry: {out}")
