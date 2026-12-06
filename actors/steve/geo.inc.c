// Exact six-part Minecraft Steve rig. Each part uses its own ModelPart pivot.
const GeoLayout steve_geo[] = {
    GEO_ASM(0, geo_steve_pose),
    GEO_OPEN_NODE(),
        GEO_TRANSLATE_ROTATE(LAYER_OPAQUE, 0, 0, 0, 0, 0, 0),
        GEO_OPEN_NODE(),
            GEO_TRANSLATE_ROTATE_WITH_DL(LAYER_OPAQUE, 0, 192, 0, 0, 0, 0, steve_head_dl),
            GEO_TRANSLATE_ROTATE_WITH_DL(LAYER_OPAQUE, 0, 192, 0, 0, 0, 0, steve_body_dl),
            GEO_TRANSLATE_ROTATE_WITH_DL(LAYER_OPAQUE, -40, 176, 0, 0, 0, 0, steve_right_arm_dl),
            GEO_TRANSLATE_ROTATE_WITH_DL(LAYER_OPAQUE, 40, 176, 0, 0, 0, 0, steve_left_arm_dl),
            GEO_TRANSLATE_ROTATE_WITH_DL(LAYER_OPAQUE, -15, 96, 0, 0, 0, 0, steve_right_leg_dl),
            GEO_TRANSLATE_ROTATE_WITH_DL(LAYER_OPAQUE, 15, 96, 0, 0, 0, 0, steve_left_leg_dl),
        GEO_CLOSE_NODE(),
    GEO_CLOSE_NODE(),
    GEO_RETURN(),
};
