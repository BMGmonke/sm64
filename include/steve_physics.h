#ifndef STEVE_PHYSICS_H
#define STEVE_PHYSICS_H

/*
 * Minecraft Steve movement constants extracted from
 * GAME_ENGINES-wiiblox (1).html, main 20-TPS engine (function tick).
 *
 * Source constants:
 *   ground acceleration = 0.10 blocks/tick^2
 *   air acceleration    = 0.02 blocks/tick^2
 *   jump impulse        = 0.42 blocks/tick
 *   gravity             = 0.08 blocks/tick^2
 *   ground drag         = 0.546 per tick
 *   air drag            = 0.91 per tick
 *   vertical drag       = 0.98 per tick
 *
 * Conversion:
 *   Steve's rendered rig is 1.875 blocks tall (32 px * 0.9375 / 16 px).
 *   SM64's Mario collision height is 160 units, so 1 block = 160 / 1.875.
 *   Minecraft is 20 TPS; SM64 updates at 30 FPS.
 *   Per-frame drag is source_drag^(20/30).
 *
 * These constants affect normal walking/jumping/falling only. Knockback,
 * damage, scripted actions, water, and other forced SM64 actions retain their
 * native action-specific movement until their adapters are implemented.
 */
#define STEVE_SM64_UNITS_PER_BLOCK 85.3333333f
#define STEVE_MC_TPS               20.0f
#define STEVE_SM64_FPS             30.0f

#define STEVE_MC_GROUND_ACCEL      113.7777778f
#define STEVE_MC_AIR_ACCEL          22.7555556f
#define STEVE_MC_JUMP_VELOCITY      23.8933333f
#define STEVE_MC_GRAVITY             3.0340741f
#define STEVE_MC_GROUND_FRICTION     0.6670000f
#define STEVE_MC_AIR_FRICTION        0.9389000f
#define STEVE_MC_VERTICAL_DRAG       0.9865772f
#define STEVE_MC_TERMINAL_VELOCITY -223.2888889f

#endif
