#ifndef DANTE_MOVES_H
#define DANTE_MOVES_H
#include "dante_controls.h"

/* All design frames are zero-based, excluding global freeze and hit stop.
   These are provisional authoring data, not measured animation frames. */
enum DanteShape {
    DS_IDLE, DS_CROUCH, DS_AIR, DS_JAB, DS_KICK, DS_LOW, DS_RISE,
    DS_AIR_CUT, DS_DIVE, DS_THRUST, DS_SWEEP, DS_GRIP, DS_SHOT,
    DS_COLUMN, DS_RAIN, DS_BEAM, DS_ICE, DS_TAG
};
enum DanteReaction {
    DR_NONE, DR_HIT, DR_LOW, DR_LAUNCH, DR_KNOCKDOWN, DR_GRAB, DR_SNAP, DR_TAG, DR_LIFT
};
enum DantePhase { DP_STARTUP, DP_ACTIVE, DP_BETWEEN, DP_RECOVERY };
enum DanteCue {
    DC_SWING = 1, DC_PROJECTILE = 2, DC_BLUE = 4, DC_GRIP = 8,
    DC_RELEASE = 16, DC_IMPACT = 32, DC_BLOCK = 64, DC_CLEAN = 128, DC_WARP = 256
};
/* Presentation requests only, with no texture or animation dependency. */
enum DanteEffect {
    DE_NONE, DE_HALO, DE_DARK, DE_CUTIN, DE_GUNFIRE, DE_ICE, DE_LIGHTNING,
    DE_TRICK_STREAK, DE_TRICK_HIDDEN, DE_TRICK_RETURN
};
typedef struct {
    const char *name;
    uint8_t startup, active, hits, period, recovery;
    uint8_t shape, reaction, damage, stop, cancel, follow;
} DanteMove;

typedef struct { int16_t left, bottom, right, top; } DanteBox;
typedef struct {
    DanteBox hurt, attack;
    uint8_t phase, strike, reaction, damage, stop, effect;
    uint16_t cues;
} DantePose;

const DanteMove *dante_move(DanteAction action);
unsigned dante_end(const DanteMove *move); /* exclusive */
unsigned dante_windows(DanteAction action, unsigned frame, bool contact);
bool dante_boosted_shot(unsigned frame, unsigned presses);
DantePose dante_pose(DanteAction action, unsigned frame, bool face_right);
#endif
