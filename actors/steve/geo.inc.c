// Steve's joints use the same 20-part ordering expected by the player animation
// evaluator, but pivots and offsets are in SM64 coordinates (Y is vertical).
const GeoLayout steve_geo[] = {
    GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, NULL), // 0 root
    GEO_OPEN_NODE(),
        GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, steve_hips_dl), // 1 pelvis
        GEO_OPEN_NODE(),
            GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 32, 0, steve_torso_dl), // 2 torso
            GEO_OPEN_NODE(),
                GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 96, 0, steve_head_dl), // 3 head
                GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 80, -48, NULL), // 4 left shoulder
                GEO_OPEN_NODE(),
                    GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, steve_left_arm_dl), // 5 upper arm
                    GEO_OPEN_NODE(),
                        GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_left_forearm_dl), // 6
                        GEO_OPEN_NODE(),
                            GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_left_hand_dl), // 7
                        GEO_CLOSE_NODE(),
                    GEO_CLOSE_NODE(),
                GEO_CLOSE_NODE(),
                GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 80, 48, NULL), // 8 right shoulder
                GEO_OPEN_NODE(),
                    GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, steve_right_arm_dl), // 9
                    GEO_OPEN_NODE(),
                        GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_right_forearm_dl), // 10
                        GEO_OPEN_NODE(),
                            GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_right_hand_dl), // 11
                        GEO_CLOSE_NODE(),
                    GEO_CLOSE_NODE(),
                GEO_CLOSE_NODE(),
            GEO_CLOSE_NODE(),
        GEO_CLOSE_NODE(),
        GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, -16, NULL), // 12 left hip
        GEO_OPEN_NODE(),
            GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, steve_left_thigh_dl), // 13
            GEO_OPEN_NODE(),
                GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_left_leg_dl), // 14
                GEO_OPEN_NODE(),
                    GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_left_foot_dl), // 15
                GEO_CLOSE_NODE(),
            GEO_CLOSE_NODE(),
        GEO_CLOSE_NODE(),
        GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 16, NULL), // 16 right hip
        GEO_OPEN_NODE(),
            GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, steve_right_thigh_dl), // 17
            GEO_OPEN_NODE(),
                GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_right_leg_dl), // 18
                GEO_OPEN_NODE(),
                    GEO_ANIMATED_PART(LAYER_OPAQUE, 0, -48, 0, steve_right_foot_dl), // 19
                GEO_CLOSE_NODE(),
            GEO_CLOSE_NODE(),
        GEO_CLOSE_NODE(),
    GEO_CLOSE_NODE(),
    GEO_RETURN(),
};
