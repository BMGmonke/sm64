#include <PR/ultratypes.h>
#include <math.h>

#include "sm64.h"
#include "geo_misc.h"
#include "engine/graph_node.h"
#include "types.h"

#include "area.h"
#include "camera.h"
#include "game_init.h"
#include "engine/math_util.h"
#include "level_update.h"
#include "levels/castle_inside/header.h"
#include "levels/ending/header.h"
#include "levels/rr/header.h"
#include "mario.h"
#include "mario_actions_cutscene.h"
#include "memory.h"
#include "object_list_processor.h"
#include "rendering_graph_node.h"
#include "save_file.h"
#include "segment2.h"

/**
 * @file geo_misc.c
 * This file contains miscellaneous geo_asm scripts.
 *
 * In particular, it builds:
 *   - the light that shows the player where to look for Tower of the Wing Cap,
 *   - the flying carpets seen in Rainbow Ride, and
 *   - the end screen displaying Peach's delicious cake.
 */

#define NUM_FLYING_CARPET_VERTICES 21
extern const s16 flying_carpet_static_vertex_data[NUM_FLYING_CARPET_VERTICES];

static s16 sCurAreaTimer = 1;
static s16 sPrevAreaTimer = 0;
static s16 sFlyingCarpetRippleTimer = 0;

s8 gFlyingCarpetState;

/* Toggled by B: first-person view with a camera-mounted-style Steve arm. */
s32 gSteveFirstPerson = FALSE;

// Minecraft HumanoidModel.setupAnim port for the six-part Steve rig.
static f32 sSteveWalk = 0.0f;
static f32 sSteveSpeed = 0.0f;
static f32 sSteveAge = 0.0f;
static f32 sSteveSwing = 0.0f;
static Vec3f sSteveLastPos = { 0.0f, 0.0f, 0.0f };
static s32 sSteveHasLastPos = FALSE;
static s16 sSteveLastUpdate = -1;
static void *sStevePartDisplayLists[7];
static s32 sStevePartDisplayListsSaved = FALSE;

static s16 steve_rad_to_angle(f32 radians) {
    return (s16) (radians * (32768.0f / 3.14159265f));
}

static void steve_pose_nodes(struct GraphNode *node, s32 *joint, f32 lp, f32 ls, f32 age, s32 sneak, f32 headX, f32 headY, f32 sw) {
    struct GraphNode *first = node;
    if (first == NULL) return;
    do {
        if (node->type == GRAPH_NODE_TYPE_TRANSLATION_ROTATION) {
            struct GraphNodeTranslationRotation *part = (struct GraphNodeTranslationRotation *) node;
            s32 i = (*joint)++;
            f32 rx = 0.0f, ry = 0.0f, rz = 0.0f;
            f32 px = 0.0f, py = 0.0f, pz = 0.0f;
            f32 bY = sins(steve_rad_to_angle(sqrtf(sw) * 6.2831853f)) * 0.2f;
            f32 f = 1.0f - sw; f *= f; f *= f; f = 1.0f - f;
            f32 f1 = sins(steve_rad_to_angle(f * 3.14159265f));
            f32 f2 = sins(steve_rad_to_angle(sw * 3.14159265f)) * -(headX - 0.7f) * 0.75f;
            f32 idleX = coss((s16) (age * 0x03AB)) * 0.05f + 0.05f;
            f32 idleSwing = sins((s16) (age * 0x02BB)) * 0.05f;
            /* sharedChild begins at the root transform (index 0); the six parts are 1..6. */
            if (i == 1) {
                rx = headX; ry = headY;
                py = 120.0f - 21.0f * sneak;
            } else if (i == 2) {
                rx = 0.5f * sneak; ry = bY;
                py = 120.0f - 16.0f * sneak;
            } else if (i == 3) {
                rx = coss((s16) (lp * 0x1B24 + 0x8000)) * ls - f1 * 1.2f - f2 + 0.4f * sneak + idleSwing;
                ry = bY * 2.0f;
                rz = idleX + sins(steve_rad_to_angle(sw * 3.14159265f)) * -0.4f;
                px = -coss(steve_rad_to_angle(bY)) * 25.0f; py = 110.0f - 16.0f * sneak; pz = -sins(steve_rad_to_angle(bY)) * 25.0f;
            } else if (i == 4) {
                rx = coss((s16) (lp * 0x1B24)) * ls + bY + 0.4f * sneak - idleSwing;
                ry = bY;
                rz = -idleX;
                px = coss(steve_rad_to_angle(bY)) * 25.0f; py = 110.0f - 16.0f * sneak; pz = sins(steve_rad_to_angle(bY)) * 25.0f;
            } else if (i == 5) {
                rx = coss((s16) (lp * 0x1B24)) * 1.4f * ls;
                px = -9.5f; py = 60.0f - 1.0f * sneak; pz = -20.0f * sneak;
            } else if (i == 6) {
                rx = coss((s16) (lp * 0x1B24 + 0x8000)) * 1.4f * ls;
                px = 9.5f; py = 60.0f - 1.0f * sneak; pz = -20.0f * sneak;
            }
            if (i >= 1 && i <= 6) {
                /* Cache each real display-list pointer before hiding parts. The
                 * renderer does not honor GRAPH_RENDER_INVISIBLE on individual
                 * transform nodes; a NULL displayList is what actually suppresses
                 * that part's geometry. */
                if (!sStevePartDisplayListsSaved) {
                    sStevePartDisplayLists[i] = part->displayList;
                }
                if (gSteveFirstPerson && i != 3) {
                    part->displayList = NULL;
                } else {
                    part->displayList = sStevePartDisplayListsSaved
                        ? sStevePartDisplayLists[i] : part->displayList;
                }
                if (gSteveFirstPerson && i == 3) {
                    /* Keep only the right arm and move it into the lower-right view. */
                    px = 38.0f;
                    py = 72.0f;
                    pz = 70.0f;
                    rx = -0.72f + idleSwing * 0.25f;
                    ry = 0.0f;
                    rz = 0.10f;
                }
                part->translation[0] = (s16) px;
                part->translation[1] = (s16) py;
                part->translation[2] = (s16) pz;
                part->rotation[0] = steve_rad_to_angle(rx);
                part->rotation[1] = steve_rad_to_angle(-ry);
                part->rotation[2] = steve_rad_to_angle(-rz);
            }
        }
        if (node->children != NULL) steve_pose_nodes(node->children, joint, lp, ls, age, sneak, headX, headY, sw);
        node = node->next;
    } while (node != first);
}

Gfx *geo_steve_pose(s32 callContext, struct GraphNode *node, UNUSED void *context) {
    if (callContext == GEO_CONTEXT_RENDER && gCurGraphNodeObject != NULL) {
        s32 hasPlayerState = (gMarioState != NULL);
        s32 sneak = FALSE;
        f32 headX = 0.0f, headY = 0.0f;

        /* Steve's rig is posed entirely by this driver. Mario's animation IDs,
         * animation frames, and AnimInfo are deliberately never consulted. */
        if (hasPlayerState) {
            /* All player actions reuse the same idle pose. */
        }

        /* Advance the Steve animation clock even during transitions where the
         * player-state pointer is temporarily unavailable. This guarantees a
         * continuously animated idle pose instead of a frozen bind pose. */
        if (sSteveLastUpdate != gAreaUpdateCounter) {
            f32 speed = 0.0f;
            if (hasPlayerState) {
                f32 dx = gMarioState->pos[0] - sSteveLastPos[0];
                f32 dz = gMarioState->pos[2] - sSteveLastPos[2];
                speed = gMarioState->forwardVel;
                if (speed < 0.0f) speed = -speed;
                if (sSteveHasLastPos) {
                    f32 movedSpeed = sqrtf(dx * dx + dz * dz);
                    if (movedSpeed > speed) speed = movedSpeed;
                } else {
                    sSteveHasLastPos = TRUE;
                }
                sSteveLastPos[0] = gMarioState->pos[0];
                sSteveLastPos[1] = gMarioState->pos[1];
                sSteveLastPos[2] = gMarioState->pos[2];
                {
                    f32 horizontalSpeed = sqrtf(gMarioState->vel[0] * gMarioState->vel[0]
                                              + gMarioState->vel[2] * gMarioState->vel[2]);
                    if (horizontalSpeed > speed) speed = horizontalSpeed;
                }
            }
            /* Drive the walk cycle from actual horizontal player movement. */
            sSteveSpeed = speed / 8.0f;
            if (sSteveSpeed > 1.0f) sSteveSpeed = 1.0f;
            sSteveWalk += sSteveSpeed * 0.22f;
            sSteveSwing = sSteveSpeed;
            sSteveAge += 1.2f;
            sSteveLastUpdate = gAreaUpdateCounter;
        }

        if (hasPlayerState) {
            f32 cameraDistance;
            s16 cameraPitch, cameraYaw;
            vec3f_get_dist_and_angle(gLakituState.pos, gLakituState.focus,
                                     &cameraDistance, &cameraPitch, &cameraYaw);
            s16 headYaw = (s16) (gLakituState.yaw - gMarioState->faceAngle[1]);
            if (headYaw > 0x3C71) headYaw = 0x3C71;
            if (headYaw < -0x3C71) headYaw = -0x3C71;
            if (cameraPitch > 0x4000) cameraPitch = 0x4000;
            if (cameraPitch < -0x4000) cameraPitch = -0x4000;
            headX = -(f32) cameraPitch * (3.14159265f / 32768.0f);
            headY = -(f32) headYaw * (3.14159265f / 32768.0f);
        }

        s32 joint = 0;
        sStevePartDisplayListsSaved = FALSE;
        steve_pose_nodes(gCurGraphNodeObject->sharedChild, &joint, sSteveWalk,
                         sSteveSpeed, sSteveAge, 0, headX, headY, sSteveSwing);
        sStevePartDisplayListsSaved = TRUE;
    }
    return NULL;
}

/**
 * Create a vertex with the given parameters and insert it into `vtx` at
 * position `n`.
 *
 * Texture coordinates are s10.5 fixed-point, which means you should left-shift the actual coordinates by 5.
 */
#ifndef GBI_FLOATS
void make_vertex(Vtx *vtx, s32 n, s16 x, s16 y, s16 z, s16 tx, s16 ty, u8 r, u8 g, u8 b, u8 a)
#else
void make_vertex(Vtx *vtx, s32 n, f32 x, f32 y, f32 z, s16 tx, s16 ty, u8 r, u8 g, u8 b, u8 a)
#endif
{
    vtx[n].v.ob[0] = x;
    vtx[n].v.ob[1] = y;
    vtx[n].v.ob[2] = z;

    vtx[n].v.flag = 0;

    vtx[n].v.tc[0] = tx;
    vtx[n].v.tc[1] = ty;

    vtx[n].v.cn[0] = r;
    vtx[n].v.cn[1] = g;
    vtx[n].v.cn[2] = b;
    vtx[n].v.cn[3] = a;
}

/**
 * Round `num` to the nearest `s16`.
 */
s16 round_float(f32 num) {
    // Note that double literals are used here, rather than float literals.
    if (num >= 0.0) {
        return num + 0.5;
    } else {
        return num - 0.5;
    }
}

/**
 * Create a display list for the light in the castle lobby that shows the
 * player where to look to enter Tower of the Wing Cap.
 */
Gfx *geo_exec_inside_castle_light(s32 callContext, struct GraphNode *node, UNUSED f32 mtx[4][4]) {
    s32 flags;
    struct GraphNodeGenerated *generatedNode;
    Gfx *displayListHead = NULL;
    Gfx *displayList = NULL;

    if (callContext == GEO_CONTEXT_RENDER) {
        flags = save_file_get_flags();
        if (gHudDisplay.stars >= 10 && !(flags & SAVE_FLAG_HAVE_WING_CAP)) {
            displayList = alloc_display_list(2 * sizeof(*displayList));

            if (displayList == NULL) {
                return NULL;
            } else {
                displayListHead = displayList;
            }

            generatedNode = (struct GraphNodeGenerated *) node;
            generatedNode->fnNode.node.flags = (generatedNode->fnNode.node.flags & 0xFF) | 0x500;

            gSPDisplayList(displayListHead++, dl_castle_lobby_wing_cap_light);
            gSPEndDisplayList(displayListHead);
        }
    }

    return displayList;
}

/**
 * Update static timer variables that control the flying carpets' ripple effect.
 */
Gfx *geo_exec_flying_carpet_timer_update(s32 callContext, UNUSED struct GraphNode *node,
                                         UNUSED f32 mtx[4][4]) {
    if (callContext != GEO_CONTEXT_RENDER) {
        sFlyingCarpetRippleTimer = 0;
        sPrevAreaTimer = gAreaUpdateCounter - 1;
        sCurAreaTimer = gAreaUpdateCounter;
        gFlyingCarpetState = FLYING_CARPET_IDLE;
    } else {
        sPrevAreaTimer = sCurAreaTimer;
        sCurAreaTimer = gAreaUpdateCounter;
        if (sPrevAreaTimer != sCurAreaTimer) {
            sFlyingCarpetRippleTimer += 0x400;
        }
    }

    return NULL;
}

/**
 * Create a display list for a flying carpet with dynamic ripples.
 */
Gfx *geo_exec_flying_carpet_create(s32 callContext, struct GraphNode *node, UNUSED f32 mtx[4][4]) {
    s16 n, row, col, x, y, z, tx, ty;
    Vtx *verts;
    struct GraphNodeGenerated *generatedNode = (struct GraphNodeGenerated *) node;

    s16 *sp64 = segmented_to_virtual(&flying_carpet_static_vertex_data);
    Gfx *displayList = NULL;
    Gfx *displayListHead = NULL;
    struct Object *curGraphNodeObject;

    if (callContext == GEO_CONTEXT_RENDER) {
        verts = alloc_display_list(NUM_FLYING_CARPET_VERTICES * sizeof(*verts));
        displayList = alloc_display_list(7 * sizeof(*displayList));
        displayListHead = displayList;

        if (verts == NULL || displayList == NULL) {
            return NULL;
        }

        generatedNode->fnNode.node.flags = (generatedNode->fnNode.node.flags & 0xFF) | 0x100;

        for (n = 0; n <= 20; n++) {
            row = n / 3;
            col = n % 3;

            x = sp64[n * 4 + 0];
            y = round_float(sins(sFlyingCarpetRippleTimer + (row << 12) + (col << 14)) * 20.0);
            z = sp64[n * 4 + 1];
            tx = sp64[n * 4 + 2];
            ty = sp64[n * 4 + 3];

            make_vertex(verts, n, x, y, z, tx, ty, 0, 127, 0, 255);
        }

        gSPDisplayList(displayListHead++, dl_flying_carpet_begin);

        // The forward half.
        gSPVertex(displayListHead++, verts, 12, 0);
        gSPDisplayList(displayListHead++, dl_flying_carpet_model_half);

        // The back half.
        gSPVertex(displayListHead++, verts + 9, 12, 0);
        gSPDisplayList(displayListHead++, dl_flying_carpet_model_half);

        gSPDisplayList(displayListHead++, dl_flying_carpet_end);
        gSPEndDisplayList(displayListHead);

        curGraphNodeObject = (struct Object *) gCurGraphNodeObject;
        if (gMarioObject->platform == curGraphNodeObject) {
            gFlyingCarpetState = FLYING_CARPET_MOVING_WITH_MARIO;
        } else if (curGraphNodeObject->oForwardVel != 0.0) {
            gFlyingCarpetState = FLYING_CARPET_MOVING_WITHOUT_MARIO;
        } else {
            gFlyingCarpetState = FLYING_CARPET_IDLE;
        }
    }

    return displayList;
}

/**
 * Create a display list for the end screen with Peach's delicious cake.
 */
Gfx *geo_exec_cake_end_screen(s32 callContext, struct GraphNode *node, UNUSED f32 mtx[4][4]) {
    struct GraphNodeGenerated *generatedNode = (struct GraphNodeGenerated *) node;
    Gfx *displayList = NULL;
    Gfx *displayListHead = NULL;

    if (callContext == GEO_CONTEXT_RENDER) {
        displayList = alloc_display_list(3 * sizeof(*displayList));
        displayListHead = displayList;

        generatedNode->fnNode.node.flags = (generatedNode->fnNode.node.flags & 0xFF) | 0x100;
#ifdef VERSION_EU
        gSPDisplayList(displayListHead++, dl_cake_end_screen);
#else
        gSPDisplayList(displayListHead++, dl_proj_mtx_fullscreen);
#endif
#ifdef VERSION_EU
        switch (eu_get_language()) {
            case LANGUAGE_ENGLISH:
                gSPDisplayList(displayListHead++, dl_cake_end_screen_eu_070296F8);
                break;
            case LANGUAGE_FRENCH:
                gSPDisplayList(displayListHead++, dl_cake_end_screen_eu_07029768);
                break;
            case LANGUAGE_GERMAN:
                gSPDisplayList(displayListHead++, dl_cake_end_screen_eu_070297D8);
                break;
        }
#else
        gSPDisplayList(displayListHead++, dl_cake_end_screen);
#endif
        gSPEndDisplayList(displayListHead);
    }

    return displayList;
}
