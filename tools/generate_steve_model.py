#!/usr/bin/env python3
"""Build Steve from the original Thwomp body mesh, scaled into six white parts."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "actors/thwomp/model.inc.c"
source = SOURCE.read_text()

# The first Thwomp display list is the complete body mesh. Its second display
# list is only the face decal, so it is intentionally excluded.
mesh_match = re.search(
    r"const Gfx thwomp_seg5_dl_0500B570\[\] = \{([\s\S]*?)\n\};",
    source,
)
if not mesh_match:
    raise SystemExit("Could not find Thwomp main mesh display list")
mesh_body = mesh_match.group(1)

vertex_arrays = {}
for match in re.finditer(
    r"static const Vtx (thwomp_seg5_vertex_[A-Fa-f0-9]+)\[\] = \{([\s\S]*?)\n\};",
    source,
):
    entries = []
    for line in match.group(2).splitlines():
        v = re.search(
            r"\{\{\{\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\},\s*0,\s*\{[^}]*\},\s*\{[^}]*\}\}\}",
            line,
        )
        if v:
            entries.append(tuple(map(int, v.groups())))
    if entries:
        vertex_arrays[match.group(1)] = entries

commands = []
for line in mesh_body.splitlines():
    line = line.strip()
    if line.startswith("gsSPVertex(") or line.startswith("gsSP2Triangles(") or line.startswith("gsSP1Triangle("):
        commands.append(line)

used = re.findall(r"gsSPVertex\((thwomp_seg5_vertex_[A-Fa-f0-9]+)", "\n".join(commands))
if not used or any(name not in vertex_arrays for name in used):
    raise SystemExit("Thwomp mesh vertex arrays could not be resolved")

# Mesh target dimensions are in classic Minecraft model units, converted to
# SM64 actor units at 5 units per model pixel.
PARTS = {
    "head": (8, 8, 8, 0),
    "body": (8, 12, 4, -6),
    "right_arm": (4, 12, 4, -6),
    "left_arm": (4, 12, 4, -6),
    "right_leg": (4, 12, 4, -6),
    "left_leg": (4, 12, 4, -6),
}
all_vertices = [v for arr in vertex_arrays.values() for v in arr]
mins = [min(v[i] for v in all_vertices) for i in range(3)]
maxs = [max(v[i] for v in all_vertices) for i in range(3)]
spans = [maxs[i] - mins[i] for i in range(3)]

def scaled_vertex(v, dims, y_center):
    width, height, depth, _ = dims
    x = round(((v[0] - (mins[0] + maxs[0]) / 2) / spans[0]) * width * 5)
    y = round(((v[1] - (mins[1] + maxs[1]) / 2) / spans[1]) * height * 5 + y_center * 5)
    z = round(((v[2] - (mins[2] + maxs[2]) / 2) / spans[2]) * depth * 5)
    return x, y, z

out = ROOT / "actors/steve/model_geometry.inc.c"
with out.open("w") as f:
    f.write("/* Thwomp main mesh reused as solid white Steve body parts. */\n")
    f.write("#define STEVE_WHITE_MESH_STATE gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE)\n")
    for part, dims in PARTS.items():
        for old_name in dict.fromkeys(used):
            name = old_name.replace("thwomp_seg5_vertex_", f"steve_{part}_vtx_")
            entries = vertex_arrays[old_name]
            f.write(f"static const Vtx {name}[{len(entries)}] = {{\n")
            for v in entries:
                x, y, z = scaled_vertex(v, dims, dims[3])
                f.write(f"    {{{{{{{x}, {y}, {z}}}, 0, {{0, 0}}, {{255, 255, 255, 255}}}}}},\n")
            f.write("};\n")
        f.write(f"const Gfx steve_{part}_dl[] = {{\n")
        f.write("    gsDPPipeSync(),\n")
        f.write("    gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE),\n")
        f.write("    gsSPClearGeometryMode(G_LIGHTING | G_CULL_BACK | G_CULL_FRONT),\n")
        for command in commands:
            for old_name in dict.fromkeys(used):
                command = command.replace(old_name, old_name.replace("thwomp_seg5_vertex_", f"steve_{part}_vtx_"))
            f.write(f"    {command}\n")
        f.write("    gsSPEndDisplayList(),\n};\n")
    f.write("#undef STEVE_WHITE_MESH_STATE\n")
print(f"Generated six white Steve parts from Thwomp main mesh: {out}")
