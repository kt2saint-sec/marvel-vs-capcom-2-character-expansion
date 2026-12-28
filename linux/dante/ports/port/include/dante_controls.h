/* A pure, facing-relative input decision for one logic tick. */
#ifndef DANTE_CONTROLS_H
#define DANTE_CONTROLS_H

#include <stdbool.h>
#include <stdint.h>
#include "key.h"

typedef enum DanteAction {
    DANTE_NONE,
    DANTE_STAND_LP, DANTE_STAND_MP, DANTE_STAND_HP,
    DANTE_STAND_LK, DANTE_STAND_MK, DANTE_STAND_HK,
    DANTE_LOW_LP, DANTE_LOW_MP, DANTE_LAUNCHER,
    DANTE_LOW_LK, DANTE_LOW_MK, DANTE_LOW_HK,
    DANTE_AIR_LP, DANTE_AIR_MP, DANTE_AIR_HP,
    DANTE_AIR_LK, DANTE_AIR_MK, DANTE_AIR_HK,
    DANTE_THROW_FORWARD, DANTE_THROW_BACK, DANTE_AIR_THROW_FORWARD, DANTE_AIR_THROW_BACK,
    DANTE_DASH_FORWARD, DANTE_DASH_BACK, DANTE_SUPER_JUMP, DANTE_AIR_HIKE, DANTE_BOLD_MOVE,
    DANTE_STINGER, DANTE_STINGER_2, DANTE_MILLION_STAB, DANTE_SCATTER_SHOT,
    DANTE_WEASEL_SHOT, DANTE_CLAY_PIGEON, DANTE_COLD_SHOWER, DANTE_WILD_STOMP,
    DANTE_PROP_SHREDDER, DANTE_RAIN_STORM,
    DANTE_MULTI_LOCK, DANTE_MULTI_LOCK_RELEASE, DANTE_ACID_RAIN,
    DANTE_CRYSTAL, DANTE_MILLION_CARATS, DANTE_HYSTERIC, DANTE_GRAPPLE, DANTE_DRIVE,
    DANTE_REVERB_SHOCK, DANTE_JET_STREAM, DANTE_REVOLVER_LIGHT, DANTE_REVOLVER_HEAVY,
    DANTE_FIREWORKS, DANTE_CRAZY_DANCE, DANTE_TWISTER, DANTE_TEMPEST, DANTE_JAM_SESSION,
    DANTE_VOLCANO_LIGHT, DANTE_VOLCANO_HEAVY, DANTE_BEEHIVE,
    DANTE_AIR_TRICK, DANTE_KILLER_BEE, DANTE_HAMMER, DANTE_SKY_DANCE,
    DANTE_AIR_PLAY, DANTE_AIR_PLAY_RELEASE,
    DANTE_MILLION_DOLLARS, DANTE_MILLION_DOLLARS_EXTRA, DANTE_DEVIL_TRIGGER,
    DANTE_AIR_RAID, DANTE_END_AIR_RAID, DANTE_THUNDER_BOLT, DANTE_VORTEX,
    DANTE_DEVIL_MUST_DIE, DANTE_TAUNT, DANTE_ASSIST_1, DANTE_ASSIST_2,
    DANTE_TAG_1, DANTE_TAG_2, DANTE_SNAP_1, DANTE_SNAP_2, DANTE_TEAM_HYPER,
    DANTE_COMMAND_COUNT,
    /* Entries below this boundary arrive through the host, never through
       the free actor's attack parser. */
    DANTE_ENTRY = DANTE_COMMAND_COUNT, DANTE_WIN, DANTE_TAG_HIT,
    DANTE_PUSHBLOCK, DANTE_TECH, DANTE_ROLL, DANTE_ACTION_COUNT
} DanteAction;

enum { DANTE_BUFFER = 15 };
enum DanteWindow {
    DANTE_CHAIN = 1,         /* contact window for another normal */
    DANTE_FOLLOW = 2,        /* current move's specific follow-up window */
    DANTE_SPECIAL = 4,
    DANTE_HYPER = 8,
    DANTE_BOLD = 16,
    DANTE_CHARGING = 32,
    DANTE_JUMP = 64
};

typedef struct DanteInput {
    /* Previous unconsumed frames, oldest first. Use 5 for neutral. */
    uint8_t history[DANTE_BUFFER], count, direction;
    /* KEY_* masks. A chord may span two adjacent frames if still held. */
    uint16_t pressed, held, previous_pressed, released;
    DanteAction current;    /* NONE when free to act */
    uint8_t windows, bars, extra_jumps;
    bool locked, airborne, devil_trigger, flying, throwable, opponent_down;
    bool punch_light_used, kick_light_used, punch_medium_used, kick_medium_used;
    uint16_t charge_button; /* initiating punch, zero for legacy single-edge callers */
    uint16_t available;     /* KEY_A1 and/or KEY_A2 for team commands */
} DanteInput;

DanteAction dante_command(const DanteInput *input);
/* A recognized but unaffordable hyper still owns its two attack edges. */
unsigned dante_rejected_buttons(const DanteInput *input);
DanteAction dante_assist(unsigned slot);  /* 0,1,2 = alpha,beta,gamma */
unsigned dante_bars(DanteAction action);  /* minimum to start, not a debit */
#endif
