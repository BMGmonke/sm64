#!/usr/bin/env python3
"""Generate N64 RGBA16 Steve skin texture and UV-mapped cuboid display lists."""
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
out = ROOT / "actors/steve/skin_texture.inc.c"
with out.open("w") as f:
    f.write("/* Generated from assets/steve/steve_skin.png; N64 RGBA16. */\n")
    f.write("static const u16 steve_skin_texture[64 * 32] = {\n")
    for i in range(0, len(tex), 16):
        f.write("    " + ", ".join(f"0x{v:04X}" for v in tex[i:i+16]) + ",\n")
    f.write("};\n")

# Each atlas rectangle is (u, v, width, height), in classic 64x32 skin pixels.
UV = {
 "head": [(8,8,8,8),(24,8,8,8),(0,8,8,8),(16,8,8,8),(8,0,8,8),(16,0,8,8)],
 "torso":[(20,20,8,12),(32,20,8,12),(16,20,4,12),(28,20,4,12),(20,16,8,4),(28,16,8,4)],
 "arm":  [(44,20,4,12),(52,20,4,12),(40,20,4,12),(48,20,4,12),(44,16,4,4),(48,16,4,4)],
 "leg":  [(4,20,4,12),(12,20,4,12),(0,20,4,12),(8,20,4,12),(4,16,4,4),(8,16,4,4)],
}
# Coordinates are (vertical X, lateral Y, depth Z). The six faces are front,
# back, left, right, top, bottom; each face is a four-vertex quad.
def faces(x0, x1, half_y, half_z):
    return [
      [(x0,-half_y,half_z),(x1,-half_y,half_z),(x1,half_y,half_z),(x0,half_y,half_z)],
      [(x0,half_y,-half_z),(x1,half_y,-half_z),(x1,-half_y,-half_z),(x0,-half_y,-half_z)],
      [(x0,-half_y,-half_z),(x1,-half_y,-half_z),(x1,-half_y,half_z),(x0,-half_y,half_z)],
      [(x0,half_y,half_z),(x1,half_y,half_z),(x1,half_y,-half_z),(x0,half_y,-half_z)],
      [(x1,-half_y,half_z),(x1,-half_y,-half_z),(x1,half_y,-half_z),(x1,half_y,half_z)],
      [(x0,-half_y,-half_z),(x0,-half_y,half_z),(x0,half_y,half_z),(x0,half_y,-half_z)],
    ]

parts = [
 ("head","head",0,128,64,64),
 ("torso","torso",-48,48,64,32),
 ("hips","torso",-24,24,64,32),
 ("left_arm","arm",-96,0,32,32),
 ("right_arm","arm",-96,0,32,32),
 ("left_forearm","arm",-96,0,32,32),
 ("right_forearm","arm",-96,0,32,32),
 ("left_hand","arm",-32,0,32,32),
 ("right_hand","arm",-32,0,32,32),
 ("left_thigh","leg",-96,0,32,32),
 ("right_thigh","leg",-96,0,32,32),
 ("left_leg","leg",-96,0,32,32),
 ("right_leg","leg",-96,0,32,32),
 ("left_foot","leg",-32,0,32,48),
 ("right_foot","leg",-32,0,32,48),
]
geom = ROOT / "actors/steve/model_geometry.inc.c"
with geom.open("w") as f:
    f.write("/* Generated UV-mapped Steve cuboids. */\n")
    for name, atlas, x0, x1, hy, hz in parts:
        verts = []
        for face, rect in zip(faces(x0,x1,hy,hz), UV[atlas]):
            u,v,w,h = rect
            uv = [(u,v+h),(u+w,v+h),(u+w,v),(u,v)]
            for (x,y,z),(s,t) in zip(face,uv):
                verts.append((x,y,z,s*32,t*32))
        f.write(f"static const Vtx steve_{name}_vtx[24] = {{\n")
        for x,y,z,s,t in verts:
            f.write(f"    {{{{{{{x}, {y}, {z}}}, 0, {{{s}, {t}}}, {{255,255,255,255}}}}}},\n")
        f.write("};\n")
        f.write(f"static const Gfx steve_{name}_dl[] = {{\n")
        f.write("    gsDPLoadTextureBlock(steve_skin_texture, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_WRAP | G_TX_NOMIRROR, G_TX_WRAP | G_TX_NOMIRROR, 6, 5, G_TX_NOLOD, G_TX_NOLOD),\n")
        f.write(f"    gsSPVertex(steve_{name}_vtx, 24, 0),\n")
        for i in range(0,24,4):
            f.write(f"    gsSP2Triangles({i}, {i+1}, {i+2}, 0, {i}, {i+2}, {i+3}, 0),\n")
        f.write("    gsSPEndDisplayList(),\n};\n")
print(f"Generated {out} and {geom}")
