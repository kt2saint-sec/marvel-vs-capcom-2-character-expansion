#include "dante_controls.h"

enum Motion { NONE, QCF, QCB, DP, DOWN_TWICE, FORWARD_TWICE, BACK_TWICE };

/* Keep four recent direction changes. A neutral separates two identical taps,
   but is optional between different directions of a circular motion. */
static enum Motion motion(const DanteInput *in) {
    unsigned previous = 5, tail = 0, age = 0;
    for (unsigned i = 0; i <= in->count; i++) {
        unsigned d = i == in->count ? in->direction : in->history[i];
        if (d != 5 && d != previous) {
            tail = ((tail << 4) | d) & 0xffff;
            age = 0;
        } else {
            age++;
        }
        previous = d;
    }
    if (age > 3) return NONE;
    if ((tail & 0xfff) == 0x623 || tail == 0x6236) return DP;
    if ((tail & 0xfff) == 0x236) return QCF;
    if ((tail & 0xfff) == 0x214) return QCB;
    if ((tail & 0xff) == 0x22) return DOWN_TWICE;
    if (age == 0 && (tail & 0xff) == 0x66) return FORWARD_TWICE;
    if (age == 0 && (tail & 0xff) == 0x44) return BACK_TWICE;
    return NONE;
}

unsigned dante_bars(DanteAction action) {
    switch (action) {
    case DANTE_DEVIL_MUST_DIE: return 3;
    case DANTE_MILLION_DOLLARS: case DANTE_DEVIL_TRIGGER:
    case DANTE_SNAP_1: case DANTE_SNAP_2: case DANTE_TEAM_HYPER: return 1;
    default: return 0;
    }
}

DanteAction dante_assist(unsigned slot) {
    static const DanteAction moves[] = { DANTE_JAM_SESSION, DANTE_CRYSTAL, DANTE_WEASEL_SHOT };
    return slot < 3 ? moves[slot] : DANTE_NONE;
}

static DanteAction hyper(const DanteInput *in, enum Motion m, unsigned buttons) {
    if (in->airborne || (in->current && !(in->windows & DANTE_HYPER))) return DANTE_NONE;
    DanteAction move = DANTE_NONE;
    if (buttons == KEY_PUNCH && m == QCF) move = DANTE_MILLION_DOLLARS;
    if (buttons == KEY_KICK && m == QCB && !in->devil_trigger) move = DANTE_DEVIL_TRIGGER;
    if (buttons == KEY_PUNCH && m == DP) move = DANTE_DEVIL_MUST_DIE;
    return in->bars >= dante_bars(move) ? move : DANTE_NONE;
}

static DanteAction team(const DanteInput *in, enum Motion m, unsigned buttons) {
    if (buttons == KEY_ASSIST) {
        return !in->airborne && !in->current && in->bars
                ? DANTE_TEAM_HYPER : DANTE_NONE;
    }
    if (buttons != KEY_A1 && buttons != KEY_A2) return DANTE_NONE;
    if (m == QCF) {
        if (!in->bars || in->airborne || (in->current && !(in->windows & DANTE_SPECIAL)))
            return DANTE_NONE;
        return buttons == KEY_A1 ? DANTE_SNAP_1 : DANTE_SNAP_2;
    }
    if (!(buttons & in->available)) return DANTE_NONE;
    return buttons == KEY_A1 ? DANTE_ASSIST_1 : DANTE_ASSIST_2;
}

unsigned dante_rejected_buttons(const DanteInput *in) {
    if (!in || in->bars >= 3 || !(in->pressed & KEY_ATCK)) return 0;
    DanteInput funded = *in;
    funded.bars = 3;
    DanteAction a = dante_command(&funded);
    if (in->bars >= dante_bars(a)) return 0;
    if (a == DANTE_MILLION_DOLLARS || a == DANTE_DEVIL_MUST_DIE) return KEY_PUNCH;
    return a == DANTE_DEVIL_TRIGGER ? KEY_KICK : 0;
}

static DanteAction follow(const DanteInput *in, unsigned b) {
    if (!(in->windows & DANTE_FOLLOW)) return DANTE_NONE;
    unsigned d = in->direction;
    switch (in->current) {
    case DANTE_STAND_HP:
        if (b == KEY_HP)
            return d == 4 ? DANTE_WEASEL_SHOT : d == 6 ? DANTE_STINGER : DANTE_SCATTER_SHOT;
        break;
    case DANTE_LAUNCHER:
        if (b == KEY_HP) return DANTE_CLAY_PIGEON;
        break;
    case DANTE_LOW_HK:
        if (b == KEY_HK && d == 3 && in->opponent_down) return DANTE_WILD_STOMP;
        if (b == KEY_HK && d <= 3) return DANTE_COLD_SHOWER;
        break;
    case DANTE_SCATTER_SHOT: case DANTE_CLAY_PIGEON: case DANTE_COLD_SHOWER:
        if (b == KEY_HP && d == 6) return DANTE_STINGER_2;
        if (b == KEY_HP && d <= 3) return DANTE_PROP_SHREDDER;
        if (b == (in->current == DANTE_COLD_SHOWER ? KEY_HK : KEY_HP)) return in->current;
        break;
    case DANTE_STINGER: case DANTE_STINGER_2: case DANTE_MILLION_STAB:
        if (b == KEY_HP) return DANTE_MILLION_STAB;
        break;
    case DANTE_AIR_HP: case DANTE_AIR_THROW_BACK: case DANTE_AIR_THROW_FORWARD:
    case DANTE_RAIN_STORM:
        if (b == KEY_HP && in->airborne) return DANTE_RAIN_STORM;
        break;
    case DANTE_WEASEL_SHOT:
        if (b == KEY_HP) return DANTE_WEASEL_SHOT;
        break;
    case DANTE_WILD_STOMP:
        if (b == KEY_HK && in->opponent_down) return DANTE_WILD_STOMP;
        break;
    case DANTE_MULTI_LOCK_RELEASE:
        if (b == KEY_LP) return DANTE_ACID_RAIN;
        break;
    case DANTE_CRYSTAL:
        if (b == KEY_LK) return DANTE_MILLION_CARATS;
        break;
    case DANTE_HYSTERIC:
        if (b == KEY_HP) return DANTE_GRAPPLE;
        break;
    case DANTE_REVERB_SHOCK: case DANTE_REVOLVER_LIGHT:
    case DANTE_REVOLVER_HEAVY: case DANTE_JET_STREAM:
        if (b == KEY_HP) return DANTE_FIREWORKS;
        if (b == KEY_HK) return DANTE_CRAZY_DANCE;
        break;
    case DANTE_TWISTER:
        if (b == KEY_LP) return DANTE_TEMPEST;
        break;
    case DANTE_VOLCANO_LIGHT: case DANTE_VOLCANO_HEAVY:
        if (b == KEY_LK || b == KEY_HK) return DANTE_BEEHIVE;
        break;
    case DANTE_KILLER_BEE:
        if (b == KEY_LK && in->airborne) return DANTE_HAMMER;
        break;
    case DANTE_MILLION_DOLLARS:
        if (b & KEY_ATCK) return DANTE_MILLION_DOLLARS_EXTRA;
        break;
    default: break;
    }
    return DANTE_NONE;
}

static DanteAction special(const DanteInput *in, enum Motion m, unsigned b) {
    if (m == DOWN_TWICE && (b & KEY_KICK)) return DANTE_AIR_TRICK;
    if (m == QCB && b == KEY_HK && in->devil_trigger)
        return in->flying ? DANTE_END_AIR_RAID : DANTE_AIR_RAID;
    if (in->airborne) {
        if (m == DP && (b & KEY_KICK) && in->devil_trigger) return DANTE_VORTEX;
        if (m != QCF) return DANTE_NONE;
        if (b == KEY_LK) return DANTE_KILLER_BEE;
        if (b == KEY_HK) return DANTE_SKY_DANCE;
        if (b == KEY_HP && in->devil_trigger) return DANTE_THUNDER_BOLT;
        if (b == KEY_LP || b == KEY_HP) return DANTE_AIR_PLAY;
    } else if (m == QCF) {
        if (b == KEY_LP) return DANTE_MULTI_LOCK;
        if (b == KEY_HP) return DANTE_HYSTERIC;
        if (b == KEY_LK) return DANTE_CRYSTAL;
        if (b == KEY_HK) return DANTE_DRIVE;
    } else if (m == QCB) {
        if (b == KEY_LP) return DANTE_REVERB_SHOCK;
        if (b == KEY_HP) return DANTE_JET_STREAM;
        if (b == KEY_LK) return DANTE_REVOLVER_LIGHT;
        if (b == KEY_HK) return DANTE_REVOLVER_HEAVY;
    } else if (m == DP) {
        if (b == KEY_LP) return DANTE_TWISTER;
        if (b == KEY_HP) return DANTE_JAM_SESSION;
        if (b == KEY_LK) return DANTE_VOLCANO_LIGHT;
        if (b == KEY_HK) return DANTE_VOLCANO_HEAVY;
    }
    return DANTE_NONE;
}

static DanteAction normal(const DanteInput *in, unsigned b) {
    unsigned d = in->direction;
    bool low = !in->airborne && d <= 3;
    if (!in->current && in->throwable && !in->opponent_down && (d == 4 || d == 6) &&
        (b == KEY_HP || b == KEY_HK)) {
        if (in->airborne) return d == 6 ? DANTE_AIR_THROW_FORWARD : DANTE_AIR_THROW_BACK;
        return d == 6 ? DANTE_THROW_FORWARD : DANTE_THROW_BACK;
    }
    if (in->current && !(in->windows & DANTE_CHAIN)) return DANTE_NONE;
    /* The air heavy may finish with HK. It cannot cycle back to lights. */
    if (in->current == DANTE_AIR_HP)
        return in->airborne && b==KEY_HK ? DANTE_AIR_HK : DANTE_NONE;
    if (b == KEY_LP) {
        if (in->current && (in->punch_medium_used || in->current == DANTE_STAND_MP ||
                            in->current == DANTE_LOW_MP || in->current == DANTE_AIR_MP)) return DANTE_NONE;
        if (in->current && (in->punch_light_used || in->current == DANTE_STAND_LP ||
                            in->current == DANTE_LOW_LP || in->current == DANTE_AIR_LP))
            return in->airborne ? DANTE_AIR_MP : low ? DANTE_LOW_MP : DANTE_STAND_MP;
        return in->airborne ? DANTE_AIR_LP : low ? DANTE_LOW_LP : DANTE_STAND_LP;
    }
    if (b == KEY_LK) {
        if (in->current && (in->kick_medium_used || in->current == DANTE_STAND_MK ||
                            in->current == DANTE_LOW_MK || in->current == DANTE_AIR_MK)) return DANTE_NONE;
        if (in->current && (in->kick_light_used || in->current == DANTE_STAND_LK ||
                            in->current == DANTE_LOW_LK || in->current == DANTE_AIR_LK))
            return in->airborne ? DANTE_AIR_MK : low ? DANTE_LOW_MK : DANTE_STAND_MK;
        return in->airborne ? DANTE_AIR_LK : low ? DANTE_LOW_LK : DANTE_STAND_LK;
    }
    if (b == KEY_HP) {
        if (in->airborne) return DANTE_AIR_HP;
        return low ? DANTE_LAUNCHER : d == 6 ? DANTE_STINGER : DANTE_STAND_HP;
    }
    if (b == KEY_HK) return in->airborne ? DANTE_AIR_HK : low ? DANTE_LOW_HK : DANTE_STAND_HK;
    return DANTE_NONE;
}

DanteAction dante_command(const DanteInput *in) {
    if (!in || in->locked || in->count > DANTE_BUFFER || in->direction < 1 || in->direction > 9 ||
        (unsigned)in->current >= DANTE_COMMAND_COUNT) return DANTE_NONE;
    for (unsigned i = 0; i < in->count; i++)
        if (in->history[i] < 1 || in->history[i] > 9) return DANTE_NONE;
    enum Motion m = motion(in);
    unsigned edge = in->pressed & (KEY_START | KEY_BUTTON);
    unsigned b = edge | (in->previous_pressed & in->held & KEY_BUTTON);
    /* Same-tick tag chords only. Mixing two successive light edges must
       never manufacture a partner switch. */
    if (b == KEY_LIGHT || b == KEY_HEAVY) b = edge;
    if (edge & KEY_START)
        return (edge & KEY_BUTTON & ~KEY_LK) == 0 && (in->held & KEY_LK) && !in->airborne && !in->current
                ? DANTE_TAUNT : DANTE_NONE;

    if (edge && (b & KEY_ASSIST)) return team(in, m, b);
    if (edge && b == (KEY_LP | KEY_HK))
        return !in->airborne && (!in->current || (in->windows & DANTE_BOLD))
                ? DANTE_BOLD_MOVE : DANTE_NONE;
    if (edge && (b == KEY_PUNCH || b == KEY_KICK)) {
        if (m == QCF || m == QCB || m == DP) return hyper(in, m, b);
        if (in->airborne || in->current) return DANTE_NONE;
        if (b == KEY_KICK) return DANTE_SUPER_JUMP;
        return in->direction == 4 ? DANTE_DASH_BACK : DANTE_DASH_FORWARD;
    }
    if (edge && (b == KEY_LIGHT || b == KEY_HEAVY)) {
        if (in->current || in->airborne) return DANTE_NONE;
        if (b == KEY_LIGHT && (in->available & KEY_A1)) return DANTE_TAG_1;
        if (b == KEY_HEAVY && (in->available & KEY_A2)) return DANTE_TAG_2;
        return DANTE_NONE;
    }
    if (in->windows & DANTE_CHARGING) {
        if (in->current == DANTE_MULTI_LOCK && (in->released & KEY_LP)) return DANTE_MULTI_LOCK_RELEASE;
        if (in->current == DANTE_AIR_PLAY && (in->released & (in->charge_button ? in->charge_button : KEY_PUNCH))) return DANTE_AIR_PLAY_RELEASE;
    }
    if (!edge) {
        if (in->airborne && in->direction >= 7 && in->count && in->history[in->count - 1] < 7 &&
            (!in->current || (in->windows & DANTE_JUMP)) &&
            in->extra_jumps < (in->devil_trigger ? 2 : 1)) return DANTE_AIR_HIKE;
        if (!in->airborne && !in->current) {
            if (m == FORWARD_TWICE) return DANTE_DASH_FORWARD;
            if (m == BACK_TWICE) return DANTE_DASH_BACK;
        }
        return DANTE_NONE;
    }
    if (b & (b - 1)) return DANTE_NONE;
    if (in->current == DANTE_RAIN_STORM && (in->windows & DANTE_FOLLOW) &&
        in->airborne && m==QCF && b==KEY_LK) return DANTE_KILLER_BEE;
    if (!in->current || (in->windows & DANTE_SPECIAL)) {
        DanteAction move = special(in, m, b);
        if (move) return move;
    }
    DanteAction extra = follow(in, b);
    return extra ? extra : normal(in, b);
}
