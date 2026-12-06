#!/usr/bin/env python3
"""Generate Steve's classic 64x32 skin as the exact 64x64 legacy atlas used by the HTML model."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
skin = Image.open(ROOT / "assets/steve/steve_skin.png").convert("RGBA")
if skin.size != (64, 32):
    raise SystemExit(f"Expected 64x32 classic skin, got {skin.size}")

# Match the HTML's 64x64 canvas and legacy left-limb mirroring exactly.
atlas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
atlas.paste(skin, (0, 0))

def mirror_region(sx, sy, w, h, dx, dy):
    region = atlas.crop((sx, sy, sx + w, sy + h))
    atlas.paste(region.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (dx, dy))

def legacy_limb(u, v, tu, tv):
    mirror_region(u + 4, v, 4, 4, tu + 4, tv)
    mirror_region(u + 8, v, 4, 4, tu + 8, tv)
    mirror_region(u + 4, v + 4, 4, 12, tu + 4, tv + 4)
    mirror_region(u + 12, v + 4, 4, 12, tu + 12, tv + 4)
    mirror_region(u, v + 4, 4, 12, tu + 8, tv + 4)
    mirror_region(u + 8, v + 4, 4, 12, tu, tv + 4)

legacy_limb(40, 16, 32, 48)  # left arm
legacy_limb(0, 16, 16, 48)   # left leg

def rgba16(px):
    r, g, b, a = px
    return ((r >> 3) << 11) | ((g >> 3) << 6) | ((b >> 3) << 1) | (a >> 7)

def write_texture(path, image, symbol):
    pixels = [rgba16(image.getpixel((x, y))) for y in range(32) for x in range(64)]
    with path.open("w") as f:
        f.write("/* Generated from the HTML's 64x64 legacy skin atlas; N64 RGBA16. */\\n")
        f.write(f"ALIGNED8 static const u16 {symbol}[64 * 32] = {{\\n")
        for i in range(0, len(pixels), 16):
            f.write("    " + ", ".join(f"0x{v:04X}" for v in pixels[i:i+16]) + ",\\n")
        f.write("};\\n")

# Each 64x32 bank fits N64 TMEM (4 KiB). The lower bank holds mirrored legacy limbs
# and transparent overlay texels, so no 64x64 texture is ever loaded at once.
top_atlas = atlas.crop((0, 0, 64, 32))
lower_atlas = atlas.crop((0, 32, 64, 64))
write_texture(ROOT / "actors/steve/skin_texture.inc.c", top_atlas, "steve_skin_texture")
write_texture(ROOT / "actors/steve/skin_lower_texture.inc.c", lower_atlas, "steve_skin_lower_texture")

# Dimensions, pivots, UV rectangles, and inflation are copied from the HTML start()/box() rig.
PARTS = {
    "head": {
        "base": (8, 8, 8, 0, 0, 0, 0, 0),
        "overlay": (8, 8, 8, 32, 0, 0.5, 0, 0),
        "base_bank": 0, "overlay_bank": 0,
    },
    "body": {
        "base": (8, 12, 4, 16, 16, 0, -12, 0),
        "overlay": (8, 12, 4, 16, 32, 0.25, -12, 0),
        "base_bank": 0, "overlay_bank": 1,
    },
    "right_arm": {
        "base": (4, 12, 4, 40, 16, 0, -10, -1),
        "overlay": (4, 12, 4, 40, 32, 0.25, -10, -1),
        "base_bank": 0, "overlay_bank": 1,
    },
    "left_arm": {
        "base": (4, 12, 4, 32, 48, 0, -10, 1),
        "overlay": (4, 12, 4, 48, 48, 0.25, -10, 1),
        "base_bank": 1, "overlay_bank": 1,
    },
    "right_leg": {
        "base": (4, 12, 4, 0, 16, 0, -12, 0),
        "overlay": (4, 12, 4, 0, 32, 0.25, -12, 0),
        "base_bank": 0, "overlay_bank": 1,
    },
    "left_leg": {
        "base": (4, 12, 4, 16, 48, 0, -12, 0),
        "overlay": (4, 12, 4, 0, 48, 0.25, -12, 0),
        "base_bank": 1, "overlay_bank": 1,
    },
}

def cube_vertices(cube, bank):
    w, h, d, u, v, inflate, y0, xo = cube
    X, Z = w / 2 + inflate, d / 2 + inflate
    A, B = y0 - inflate, y0 + h + inflate
    if bank:
        v -= 32
    faces = [
        ([(-X,A,Z),(X,A,Z),(X,B,Z),(-X,B,Z)], u+d, v+d, w, h, (0,0,127)),
        ([(X,A,-Z),(-X,A,-Z),(-X,B,-Z),(X,B,-Z)], u+2*d+w, v+d, w, h, (0,0,-127)),
        ([(-X,A,-Z),(-X,A,Z),(-X,B,Z),(-X,B,-Z)], u, v+d, d, h, (-127,0,0)),
        ([(X,A,Z),(X,A,-Z),(X,B,-Z),(X,B,Z)], u+d+w, v+d, d, h, (127,0,0)),
        ([(-X,B,Z),(X,B,Z),(X,B,-Z),(-X,B,-Z)], u+d, v, w, d, (0,127,0)),
        ([(-X,A,-Z),(X,A,-Z),(X,A,Z),(-X,A,Z)], u+d+w, v, w, d, (0,-127,0)),
    ]
    verts = []
    for corners, rx, ry, rw, rh, normal in faces:
        uv = [(rx, ry+rh), (rx+rw, ry+rh), (rx+rw, ry), (rx, ry)]
        for i in range(4):
            x, y, z = corners[i]
            s, t = uv[i]
            verts.append((round((x+xo)*5), round(y*5), round(z*5),
                          round(s*32), round(t*32), *normal))
    return verts

def write_vertices(f, name, suffix, vertices):
    f.write(f"static const Vtx steve_{name}_{suffix}_vtx[24] = {{\\n")
    for x, y, z, s, t, nx, ny, nz in vertices:
        f.write(f"    {{{{{{{x}, {y}, {z}}}, 0, {{{s}, {t}}}, {{{nx},{ny},{nz},255}}}}}},\\n")
    f.write("};\\n")

out = ROOT / "actors/steve/model_geometry.inc.c"
with out.open("w") as f:
    f.write("/* Exact six-face Steve cubes and UVs ported from GAME_ENGINES-wiiblox (1).html. */\\n")
    f.write("static const Lights1 steve_lights = gdSPDefLights1(0x7f, 0x7f, 0x7f, 0xff, 0xff, 0xff, 0x28, 0x28, 0x28);\\n")
    for name, part in PARTS.items():
        base = cube_vertices(part["base"], part["base_bank"])
        overlay = cube_vertices(part["overlay"], part["overlay_bank"])
        write_vertices(f, name, "base", base)
        write_vertices(f, name, "overlay", overlay)
        f.write(f"const Gfx steve_{name}_dl[] = {{\\n")
        f.write("    gsDPPipeSync(),\\n")
        f.write("    gsDPSetTextureFilter(G_TF_POINT),\\n")
        f.write("    gsDPSetTextureLOD(G_TL_TILE),\\n")
        f.write("    gsDPSetCombineMode(G_CC_MODULATERGB, G_CC_MODULATERGB),\\n")
        f.write("    gsSPSetLights1(steve_lights),\\n")
        f.write("    gsSPSetGeometryMode(G_LIGHTING),\\n")
        f.write("    gsSPClearGeometryMode(G_CULL_BACK | G_CULL_FRONT),\\n")
        f.write("    gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_ON),\\n")
        base_tex = "steve_skin_lower_texture" if part["base_bank"] else "steve_skin_texture"
        overlay_tex = "steve_skin_lower_texture" if part["overlay_bank"] else "steve_skin_texture"
        f.write(f"    gsDPLoadTextureBlock({base_tex}, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_CLAMP, G_TX_CLAMP, 6, 5, G_TX_NOLOD, G_TX_NOLOD),\\n")
        f.write("    gsDPSetTextureFilter(G_TF_POINT),\\n")
        f.write(f"    gsSPVertex(steve_{name}_base_vtx, 24, 0),\\n")
        for face in range(6):
            i = face * 4
            f.write(f"    gsSP2Triangles({i}, {i+1}, {i+2}, 0, {i}, {i+2}, {i+3}, 0),\\n")
        f.write("    gsDPPipeSync(),\\n")
        f.write("    gsDPSetAlphaCompare(G_AC_THRESHOLD),\\n")
        f.write("    gsDPSetBlendColor(0, 0, 0, 0x80),\\n")
        f.write("    gsDPSetCombineMode(G_CC_MODULATERGBA, G_CC_MODULATERGBA),\\n")
        f.write(f"    gsDPLoadTextureBlock({overlay_tex}, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_CLAMP, G_TX_CLAMP, 6, 5, G_TX_NOLOD, G_TX_NOLOD),\\n")
        f.write("    gsDPSetTextureFilter(G_TF_POINT),\\n")
        f.write(f"    gsSPVertex(steve_{name}_overlay_vtx, 24, 0),\\n")
        for face in range(6):
            i = face * 4
            f.write(f"    gsSP2Triangles({i}, {i+1}, {i+2}, 0, {i}, {i+2}, {i+3}, 0),\\n")
        f.write("    gsDPSetAlphaCompare(G_AC_NONE),\\n")
        f.write("    gsDPSetCombineMode(G_CC_MODULATERGB, G_CC_MODULATERGB),\\n")
        f.write("    gsSPSetGeometryMode(G_CULL_BACK),\\n")
        f.write("    gsSPEndDisplayList(),\\n};\\n")
print(f"Generated exact Steve atlas and six-face model: {out}")
