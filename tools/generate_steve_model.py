#!/usr/bin/env python3
"""Generate Steve's exact classic 64x32 Minecraft model atlas and N64 cuboids."""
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
    f.write("/* Generated from assets/steve/steve_skin.png; N64 RGBA16. */\n")
    f.write("ALIGNED8 static const u16 steve_skin_texture[64 * 32] = {\n")
    for i in range(0, len(tex), 16):
        f.write("    " + ", ".join(f"0x{v:04X}" for v in tex[i:i+16]) + ",\n")
    f.write("};\n")

# Base-layer Minecraft ModelPart.Cube definitions from the HTML reference.
# Classic 64x32 skins mirror the right arm/leg UVs for the left limbs.
PARTS = {
    "head": (8, 8, 8, 0, 0, 0, 0, 0, False),
    "body": (8, 12, 4, 16, 16, 0, -12, 0, False),
    "right_arm": (4, 12, 4, 40, 16, 0, -10, -1, False),
    "left_arm": (4, 12, 4, 40, 16, 0, -10, 1, True),
    "right_leg": (4, 12, 4, 0, 16, 0, -12, 0, False),
    "left_leg": (4, 12, 4, 0, 16, 0, -12, 0, True),
}

def cube_vertices(w, h, d, u, v, inflate, y0, xo, mirror_uv):
    X, Z = w / 2 + inflate, d / 2 + inflate
    A, B = y0 - inflate, y0 + h + inflate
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
        if mirror_uv:
            uv = [(rx+rw, ry+rh), (rx, ry+rh), (rx, ry), (rx+rw, ry)]
        else:
            uv = [(rx, ry+rh), (rx+rw, ry+rh), (rx+rw, ry), (rx, ry)]
        for i in range(4):
            x, y, z = corners[i]
            s, t = uv[i]
            # Keep the atlas rectangle edges exact, matching the reference model UVs.
            # The RDP point sampler selects individual texels; inset UVs distort the atlas.
            verts.append((round((x+xo)*5), round(y*5), round(z*5), round(s * 32), round(t * 32), *normal))
    return verts

out = ROOT / "actors/steve/model_geometry.inc.c"
with out.open("w") as f:
    f.write("/* Generated exact Minecraft Steve ModelPart cubes and classic skin UVs. */\n")
    f.write("static const Lights1 steve_lights = gdSPDefLights1(0x7f, 0x7f, 0x7f, 0xff, 0xff, 0xff, 0x28, 0x28, 0x28);\n")
    for name, cube in PARTS.items():
        verts = cube_vertices(*cube)
        f.write(f"static const Vtx steve_{name}_vtx[24] = {{\n")
        for x, y, z, s, t, nx, ny, nz in verts:
            f.write(f"    {{{{{{{x}, {y}, {z}}}, 0, {{{s}, {t}}}, {{{nx},{ny},{nz},255}}}}}},\n")
        f.write("};\n")
        f.write(f"const Gfx steve_{name}_dl[] = {{\n")
        f.write("    gsDPPipeSync(),\n")
        f.write("    gsDPSetTextureFilter(G_TF_POINT),\n")
        f.write("    gsDPSetCombineMode(G_CC_MODULATERGB, G_CC_MODULATERGB),\n")
        f.write("    gsSPSetLights1(steve_lights),\n")
        f.write("    gsSPSetGeometryMode(G_LIGHTING),\n")
        f.write("    gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_ON),\n")
        f.write("    gsDPLoadTextureBlock(steve_skin_texture, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_CLAMP, G_TX_CLAMP, 6, 5, G_TX_NOLOD, G_TX_NOLOD),\n")
        f.write("    gsDPPipeSync(),\n")
        f.write("    gsDPSetTextureFilter(G_TF_POINT),\n")
        f.write("    gsSPClearGeometryMode(G_CULL_BACK | G_CULL_FRONT),\n")
        f.write(f"    gsSPVertex(steve_{name}_vtx, 24, 0),\n")
        for face in range(6):
            i = face * 4
            f.write(f"    gsSP2Triangles({i}, {i+1}, {i+2}, 0, {i}, {i+2}, {i+3}, 0),\n")
            # Emit reverse winding too: every cuboid side survives either cull convention.
            f.write(f"    gsSP2Triangles({i+2}, {i+1}, {i}, 0, {i+3}, {i+2}, {i}, 0),\n")
        f.write("    gsSPSetGeometryMode(G_CULL_BACK),\n")
        f.write("    gsSPEndDisplayList(),\n};\n")
print(f"Generated classic Steve geometry: {out}")
