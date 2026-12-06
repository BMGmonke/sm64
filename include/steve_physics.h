#ifndef STEVE_PHYSICS_H
#define STEVE_PHYSICS_H

/*
 * Minecraft Steve movement constants extracted from
 * GAME_ENGINES-wiiblox (1).html, main 20-TPS engine (function tick).
 *
 * Source constants:
 *   ground acceleration = 0.10 blocks/tick
 *   air acceleration    = 0.02 blocks/tick
 *   jump impulse        = 0.42 blocks/tick
 *   gravity             = 0.08 blocks/tick^2
 *   ground drag         = 0.546 per tick
 *   air drag            = 0.91 per tick
 *   vertical drag       = 0.98 per tick
 *
 * Scale: the HTML Steve rig is 1.875 blocks tall; SM64's collision height is
 * 160 units, so 1 block = 85.333333 SM64 units. SM64 updates at 30 FPS while
 * the HTML engine updates at 20 TPS.
 *
 * Drag is converted with pow(source_drag, 20/30). Acceleration is converted
 * from the exact source recurrence's equilibrium speed, so the converted
 * 30-FPS recurrence preserves Minecraft's terminal horizontal speed instead
 * of multiplying per-tick acceleration by a wrong squared time ratio.
 *
 * These constants affect ordinary walking/jumping/falling only. Damage,
 * knockback, scripted movement and other forced SM64 actions retain native
 * action-specific movement until their Steve adapters are implemented.
 */
#define STEVE_SM64_UNITS_PER_BLOCK 85.3333333f
#define STEVE_MC_GROUND_ACCEL        3.3999281f
#define STEVE_MC_AIR_ACCEL           0.7465353f
#define STEVE_MC_JUMP_VELOCITY      23.8933333f
#define STEVE_MC_GRAVITY             3.0238466f
#define STEVE_MC_GROUND_FRICTION     0.6680287f
#define STEVE_MC_AIR_FRICTION        0.9390620f
#define STEVE_MC_VERTICAL_DRAG       0.9866218f
#define STEVE_MC_TERMINAL_VELOCITY -223.0044444f

#endif
