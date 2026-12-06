#ifndef STEVE_PHYSICS_H
#define STEVE_PHYSICS_H

/*
 * Steve movement port from GAME_ENGINES-wiiblox (1).html.
 *
 * The source HTML simulates Minecraft at 20 TPS. The SM64 game loop runs at
 * 30 FPS, and the HTML's Mario test arena uses 0.01 world units per SM64 unit.
 * Convert per-tick accelerations/velocities into SM64 units per frame.
 *
 * Ground: (v + input * 0.1 blocks/tick^2) * 0.546 friction
 * Air:    (v + input * 0.02 blocks/tick^2) * 0.91 friction
 * Jump:   0.42 blocks/tick
 * Gravity:(v - 0.08 blocks/tick^2) * 0.98
 *
 * Forced/cutscene/knockback actions deliberately keep their original SM64
 * physics; only ordinary locomotion actions use these values.
 */
#define STEVE_MC_GROUND_ACCEL       4.4444444f
#define STEVE_MC_GROUND_FRICTION    0.6670000f
#define STEVE_MC_AIR_ACCEL          0.8888889f
#define STEVE_MC_AIR_FRICTION       0.9390000f
#define STEVE_MC_JUMP_VELOCITY      28.0000000f
#define STEVE_MC_GRAVITY            3.5555556f
#define STEVE_MC_VERTICAL_DRAG      0.9866000f
#define STEVE_MC_TERMINAL_VELOCITY -261.3333333f

#endif
