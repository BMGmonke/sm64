#!/usr/bin/env python3
"""Build Steve from the wooden sign's rectangular board mesh, scaled into six white parts."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "actors/wooden_signpost/model.inc.c"
source = SOURCE.read_text()

# Use both board faces; exclude the pole and all sign textures.
mesh_bodies = []
for display_list in ("0302DC40", "0302DCD0"):
    mesh_match = re.search(
        rf"const Gfx wooden_signpost_seg3_dl_{display_list}\[\] = \{{([\s\S]*?)\n\}};",
        source,
    )
    if not mesh_match:
        raise SystemExit(f"Could not find sign board display list {display_list}")
    mesh_bodies.append(mesh_match.group(1))
mesh_body = "\n".join(mesh_bodies)

vertex_arrays = {}
for match in re.finditer(
    r"static const Vtx (wooden_signpost_seg3_vertex_[A-Fa-f0-9]+)\[\] = \{([\s\S]*?)\n\};",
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

used = list(dict.fromkeys(re.findall(
    r"gsSPVertex\((wooden_signpost_seg3_vertex_[A-Fa-f0-9]+)", "\n".join(commands)
)))
if not used or any(name not in vertex_arrays for name in used):
    raise SystemExit("Wooden sign board vertex arrays could not be resolved")

# Compute bounds from the board mesh vertices only (never the signpost).
all_vertices = [v for name in used for v in vertex_arrays[name]]
mins = [min(v[i] for v in all_vertices) for i in range(3)]
maxs = [max(v[i] for v in all_vertices) for i in range(3)]
spans = [maxs[i] - mins[i] for i in range(3)]
if any(span == 0 for span in spans):
    raise SystemExit("Wooden sign board has a degenerate dimension")

# Classic Minecraft model units, converted to SM64 actor units.
PARTS = {
    "head": (8, 8, 8, 0),
    "body": (8, 12, 4, -6),
    "right_arm": (4, 12, 4, -6),
    "left_arm": (4, 12, 4, -6),
    "right_leg": (4, 12, 4, -6),
    "left_leg": (4, 12, 4, -6),
}

def scaled_vertex(v, dims):
    width, height, depth, y_center = dims
    x = round(((v[0] - (mins[0] + maxs[0]) / 2) / spans[0]) * width * 5)
    y = round(((v[1] - (mins[1] + maxs[1]) / 2) / spans[1]) * height * 5 + y_center * 5)
    z = round(((v[2] - (mins[2] + maxs[2]) / 2) / spans[2]) * depth * 5)
    return x, y, z

out = ROOT / "actors/steve/model_geometry.inc.c"
with out.open("w") as f:
    f.write("/* Wooden sign board mesh reused as solid white Steve body parts. */\n")
    for part, dims in PARTS.items():
        for old_name in used:
            name = old_name.replace("wooden_signpost_seg3_vertex_", f"steve_{part}_vtx_")
            entries = vertex_arrays[old_name]
            f.write(f"static const Vtx {name}[{len(entries)}] = {{\n")
            for v in entries:
                x, y, z = scaled_vertex(v, dims)
                f.write(f"    {{{{{{{x}, {y}, {z}}}, 0, {{0, 0}}, {{255, 255, 255, 255}}}}}},\n")
            f.write("};\n")
        f.write(f"const Gfx steve_{part}_dl[] = {{\n")
        f.write("    gsDPPipeSync(),\n")
        f.write("    gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE),\n")
        f.write("    gsSPClearGeometryMode(G_LIGHTING | G_CULL_BACK | G_CULL_FRONT),\n")
        for command in commands:
            for old_name in used:
                command = command.replace(old_name, old_name.replace("wooden_signpost_seg3_vertex_", f"steve_{part}_vtx_"))
            f.write(f"    {command}\n")
        f.write("    gsSPEndDisplayList(),\n};\n")
print(f"Generated six white Steve parts from wooden sign board mesh: {out}")
