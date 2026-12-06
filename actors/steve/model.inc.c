// Minecraft Steve: low-poly cuboid body, rendered in the Mario player slot.
static const Vtx steve_cube_vtx[8] = {
    {{{-50, -50,  50}, 0, {0, 0}, {255, 255, 255, 255}}},
    {{{ 50, -50,  50}, 0, {0, 0}, {255, 255, 255, 255}}},
    {{{ 50,  50,  50}, 0, {0, 0}, {255, 255, 255, 255}}},
    {{{-50,  50,  50}, 0, {0, 0}, {255, 255, 255, 255}}},
    {{{-50, -50, -50}, 0, {0, 0}, {255, 255, 255, 255}}},
    {{{ 50, -50, -50}, 0, {0, 0}, {255, 255, 255, 255}}},
    {{{ 50,  50, -50}, 0, {0, 0}, {255, 255, 255, 255}}},
    {{{-50,  50, -50}, 0, {0, 0}, {255, 255, 255, 255}}},
};

const Gfx steve_cube_dl[] = {
    gsSPVertex(steve_cube_vtx, 8, 0),
    gsSP2Triangles(0, 1, 2, 0, 0, 2, 3, 0),
    gsSP2Triangles(5, 4, 7, 0, 5, 7, 6, 0),
    gsSP2Triangles(4, 0, 3, 0, 4, 3, 7, 0),
    gsSP2Triangles(1, 5, 6, 0, 1, 6, 2, 0),
    gsSP2Triangles(3, 2, 6, 0, 3, 6, 7, 0),
    gsSP2Triangles(4, 5, 1, 0, 4, 1, 0, 0),
    gsSPEndDisplayList(),
};

#define STEVE_COLORED_DL(name, r, g, b) \
const Gfx name[] = { \
    gsDPSetPrimColor(0, 0, r, g, b, 255), \
    gsSPDisplayList(steve_cube_dl), \
    gsSPEndDisplayList(), \
}
STEVE_COLORED_DL(steve_skin_dl, 190, 145, 105);
STEVE_COLORED_DL(steve_shirt_dl, 35, 95, 190);
STEVE_COLORED_DL(steve_pants_dl, 45, 55, 125);
STEVE_COLORED_DL(steve_shoes_dl, 75, 55, 40);
#undef STEVE_COLORED_DL
