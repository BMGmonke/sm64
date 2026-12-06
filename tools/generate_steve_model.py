#!/usr/bin/env python3
"""Generate solid white six-face rectangular prisms for Steve."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Plain, untextured white rectangular prisms. Each face owns four vertices,
# avoiding shared-vertex normal/UV artifacts and making every face explicit.
PARTS = {
    "head": (8, 8, 8, 0, 0, 0),
    "body": (8, 12, 4, 0, -12, 0),
    "right_arm": (4, 12, 4, -1, -10, 0),
    "left_arm": (4, 12, 4, 1, -10, 0),
    "right_leg": (4, 12, 4, 0, -12, 0),
    "left_leg": (4, 12, 4, 0, -12, 0),
}

def cube_vertices(part):
    w, h, d, xo, y0, _ = part
    X, Z = w / 2, d / 2
    A, B = y0, y0 + h
    faces = [
        [(-X,A,Z),(X,A,Z),(X,B,Z),(-X,B,Z)],
        [(X,A,-Z),(-X,A,-Z),(-X,B,-Z),(X,B,-Z)],
        [(-X,A,-Z),(-X,A,Z),(-X,B,Z),(-X,B,-Z)],
        [(X,A,Z),(X,A,-Z),(X,B,-Z),(X,B,Z)],
        [(-X,B,Z),(X,B,Z),(X,B,-Z),(-X,B,-Z)],
        [(-X,A,-Z),(X,A,-Z),(X,A,Z),(-X,A,Z)],
    ]
    verts = []
    for corners in faces:
        for x, y, z in corners:
            verts.append((round((x + xo) * 5), round(y * 5), round(z * 5), 0, 0, 255, 255, 255))
    return verts

def write_vertices(f, name, suffix, vertices):
    f.write(f"static const Vtx steve_{name}_{suffix}_vtx[24] = {{\n")
    for x, y, z, s, t, nx, ny, nz in vertices:
        f.write(f"    {{{{{{{x}, {y}, {z}}}, 0, {{{s}, {t}}}, {{{nx},{ny},{nz},255}}}}}},\n")
    f.write("};\n")

out = ROOT / "actors/steve/model_geometry.inc.c"
with out.open("w") as f:
    f.write("/* Generated untextured Steve block geometry: six faces per prism. */\n")
    for name, part in PARTS.items():
        vertices = cube_vertices(part)
        write_vertices(f, name, "base", vertices)
        f.write(f"const Gfx steve_{name}_dl[] = {{\n")
        f.write("    gsDPPipeSync(),\n")
        f.write("    gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE),\n")
        f.write("    gsSPClearGeometryMode(G_LIGHTING | G_CULL_BACK | G_CULL_FRONT),\n")
        f.write(f"    gsSPVertex(steve_{name}_base_vtx, 24, 0),\n")
        for face in range(6):
            i = face * 4
            # Draw both windings so culling cannot hide a prism face.
            f.write(f"    gsSP2Triangles({i}, {i+1}, {i+2}, 0, {i}, {i+2}, {i+3}, 0),\\n")
            f.write(f"    gsSP2Triangles({i+2}, {i+1}, {i}, 0, {i+3}, {i+2}, {i}, 0),\\n")
        f.write("    gsSPEndDisplayList(),\n};\n")
print(f"Generated six-face white Steve geometry: {out}")
