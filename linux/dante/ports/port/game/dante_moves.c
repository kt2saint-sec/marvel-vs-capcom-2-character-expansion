#include "dante_moves.h"
#include <stddef.h>

/* Design budgets for a 144 HP dummy before the host applies defense/scaling.
   Contact slots count once, irrespective of how many frames each spans. */
#define MOVE(k,body,kind,s,a,n,p,r,d,h,c,f) \
    [DANTE_##k] = {#k,s,a,n,p,r,DS_##body,DR_##kind,d,h,c,f}
#define STATE(k,body,d) MOVE(k,body,NONE,0,0,0,0,d,0,0,0,0)
#define NORMAL(k,b,t,s,a,r,d,h,c,f) MOVE(k,b,t,s,a,1,0,r,d,h,c,f)
#define LIGHT (DANTE_CHAIN|DANTE_SPECIAL|DANTE_HYPER|DANTE_BOLD)
#define HEAVY (DANTE_SPECIAL|DANTE_HYPER|DANTE_BOLD)
#define PROJECTILE DANTE_HYPER
#define GRAB(k) MOVE(k,GRIP,GRAB,3,1,1,0,22,16,8,0,0)
static const DanteMove moves[DANTE_ACTION_COUNT] = {
    STATE(NONE,IDLE,1),
    NORMAL(STAND_LP,JAB,HIT,4,3,7,4,4,LIGHT,0),
    NORMAL(STAND_MP,JAB,HIT,6,4,9,7,5,LIGHT,0),
    NORMAL(STAND_HP,SWEEP,HIT,9,4,15,12,7,HEAVY,10),
    NORMAL(STAND_LK,KICK,HIT,5,3,7,4,4,LIGHT,0),
    NORMAL(STAND_MK,KICK,HIT,7,4,9,7,5,LIGHT,0),
    NORMAL(STAND_HK,KICK,KNOCKDOWN,10,5,15,13,8,HEAVY,0),
    NORMAL(LOW_LP,LOW,HIT,4,3,8,4,4,LIGHT,0),
    NORMAL(LOW_MP,LOW,HIT,6,3,10,7,5,LIGHT,0),
    NORMAL(LAUNCHER,RISE,LAUNCH,8,4,16,11,7,HEAVY|DANTE_JUMP,10),
    NORMAL(LOW_LK,LOW,LOW,5,3,8,4,4,LIGHT,0),
    NORMAL(LOW_MK,LOW,LOW,7,4,10,7,5,LIGHT,0),
    NORMAL(LOW_HK,LOW,KNOCKDOWN,9,5,17,12,7,HEAVY,10),
    NORMAL(AIR_LP,AIR_CUT,HIT,4,3,6,4,4,LIGHT,0),
    NORMAL(AIR_MP,AIR_CUT,HIT,6,4,8,6,5,LIGHT,0),
    NORMAL(AIR_HP,AIR_CUT,HIT,8,5,12,10,6,HEAVY|DANTE_CHAIN,9),
    NORMAL(AIR_LK,DIVE,HIT,5,3,7,4,4,LIGHT,0),
    NORMAL(AIR_MK,DIVE,HIT,6,4,9,7,5,LIGHT,0),
    NORMAL(AIR_HK,DIVE,KNOCKDOWN,9,5,13,12,7,HEAVY,0),
    GRAB(THROW_FORWARD), GRAB(THROW_BACK),
    MOVE(AIR_THROW_FORWARD,GRIP,GRAB,3,1,1,0,22,14,8,0,10),
    MOVE(AIR_THROW_BACK,GRIP,GRAB,3,1,1,0,22,14,8,0,10),
    STATE(DASH_FORWARD,IDLE,15), STATE(DASH_BACK,IDLE,15),
    STATE(SUPER_JUMP,IDLE,4), STATE(AIR_HIKE,AIR,3),
    STATE(BOLD_MOVE,AIR,11),
    NORMAL(STINGER,THRUST,HIT,9,5,18,12,7,DANTE_BOLD,12),
    NORMAL(STINGER_2,THRUST,HIT,7,5,17,12,7,DANTE_BOLD,12),
    MOVE(MILLION_STAB,THRUST,LAUNCH,3,2,5,4,15,15,3,DANTE_HYPER,10),
    NORMAL(SCATTER_SHOT,SHOT,HIT,5,3,13,5,4,PROJECTILE,10),
    NORMAL(WEASEL_SHOT,SHOT,HIT,5,3,15,5,4,PROJECTILE,10),
    NORMAL(CLAY_PIGEON,SHOT,HIT,5,4,14,5,4,PROJECTILE,10),
    NORMAL(COLD_SHOWER,SHOT,HIT,5,3,14,5,4,PROJECTILE,10),
    NORMAL(WILD_STOMP,LOW,KNOCKDOWN,6,4,14,5,4,HEAVY,8),
    MOVE(PROP_SHREDDER,RISE,LAUNCH,6,2,4,4,15,15,4,DANTE_JUMP|HEAVY,0),
    MOVE(RAIN_STORM,RAIN,HIT,5,2,4,5,15,12,3,0,12),
    STATE(MULTI_LOCK,IDLE,46),
    MOVE(MULTI_LOCK_RELEASE,SHOT,HIT,4,3,3,6,14,15,4,PROJECTILE,12),
    MOVE(ACID_RAIN,RAIN,KNOCKDOWN,12,3,4,6,14,16,3,PROJECTILE,0),
    MOVE(CRYSTAL,ICE,HIT,10,16,3,16,11,12,4,PROJECTILE,12),
    MOVE(MILLION_CARATS,COLUMN,LAUNCH,7,3,4,5,18,15,4,PROJECTILE,0),
    MOVE(HYSTERIC,SHOT,HIT,12,3,4,5,16,14,4,PROJECTILE,12),
    NORMAL(GRAPPLE,THRUST,HIT,8,5,18,13,7,DANTE_HYPER,0),
    NORMAL(DRIVE,SHOT,KNOCKDOWN,14,12,16,16,6,PROJECTILE,0),
    NORMAL(REVERB_SHOCK,THRUST,LAUNCH,9,5,14,12,6,DANTE_HYPER,12),
    MOVE(JET_STREAM,SWEEP,HIT,8,3,4,6,18,16,4,DANTE_HYPER,16),
    MOVE(REVOLVER_LIGHT,SWEEP,HIT,7,3,3,5,13,12,4,DANTE_HYPER,13),
    MOVE(REVOLVER_HEAVY,SWEEP,KNOCKDOWN,10,3,4,6,16,16,5,DANTE_HYPER,16),
    MOVE(FIREWORKS,SHOT,HIT,8,3,5,5,18,17,4,PROJECTILE,0),
    MOVE(CRAZY_DANCE,SWEEP,KNOCKDOWN,7,3,6,5,21,18,4,0,0),
    MOVE(TWISTER,COLUMN,LAUNCH,8,4,3,6,16,12,4,PROJECTILE,12),
    MOVE(TEMPEST,COLUMN,LAUNCH,9,4,4,6,18,16,4,PROJECTILE,0),
    MOVE(JAM_SESSION,COLUMN,LAUNCH,11,3,10,4,19,19,4,PROJECTILE,0),
    NORMAL(VOLCANO_LIGHT,RISE,LAUNCH,6,5,16,12,6,DANTE_HYPER|DANTE_JUMP,10),
    NORMAL(VOLCANO_HEAVY,RISE,LAUNCH,9,6,18,15,7,DANTE_HYPER|DANTE_JUMP,12),
    MOVE(BEEHIVE,DIVE,KNOCKDOWN,6,3,3,5,16,15,5,DANTE_HYPER,0),
    STATE(AIR_TRICK,AIR,21),
    NORMAL(KILLER_BEE,DIVE,KNOCKDOWN,6,11,13,12,6,0,13),
    NORMAL(HAMMER,DIVE,KNOCKDOWN,8,6,15,16,7,0,0),
    MOVE(SKY_DANCE,AIR_CUT,KNOCKDOWN,7,3,5,5,16,16,4,0,0),
    STATE(AIR_PLAY,AIR,46),
    NORMAL(AIR_PLAY_RELEASE,SHOT,HIT,4,14,12,13,5,0,0),
    MOVE(MILLION_DOLLARS,BEAM,KNOCKDOWN,12,2,28,3,24,43,3,0,60),
    STATE(MILLION_DOLLARS_EXTRA,IDLE,1),
    STATE(DEVIL_TRIGGER,IDLE,24),
    STATE(AIR_RAID,AIR,9), STATE(END_AIR_RAID,AIR,6),
    NORMAL(THUNDER_BOLT,SHOT,HIT,7,12,14,14,4,0,0),
    MOVE(VORTEX,AIR_CUT,HIT,7,4,4,6,13,17,5,0,0),
    MOVE(DEVIL_MUST_DIE,THRUST,KNOCKDOWN,10,2,11,6,28,62,5,0,0),
    STATE(TAUNT,IDLE,58),
    STATE(ASSIST_1,IDLE,1), STATE(ASSIST_2,IDLE,1),
    STATE(TAG_1,IDLE,1), STATE(TAG_2,IDLE,1),
    NORMAL(SNAP_1,THRUST,SNAP,8,4,15,6,6,0,0),
    NORMAL(SNAP_2,THRUST,SNAP,8,4,15,6,6,0,0),
    STATE(TEAM_HYPER,IDLE,1),
    STATE(ENTRY,IDLE,66), STATE(WIN,IDLE,88),
    NORMAL(TAG_HIT,TAG,TAG,5,8,14,9,6,0,0),
    STATE(PUSHBLOCK,IDLE,12), STATE(TECH,IDLE,10), STATE(ROLL,CROUCH,21)
};

const DanteMove *dante_move(DanteAction a) {
    return (unsigned)a < DANTE_ACTION_COUNT ? &moves[a] : NULL;
}

unsigned dante_end(const DanteMove *m) {
    return m->startup + (m->hits ? (m->hits - 1) * m->period + m->active : 0) + m->recovery;
}

/* Each new press empowers a late round, never the knockdown or recovery. */
bool dante_boosted_shot(unsigned frame, unsigned presses) {
    const DanteMove *m = &moves[DANTE_MILLION_DOLLARS];
    if (frame < m->startup || !presses) return false;
    unsigned elapsed = frame - m->startup;
    unsigned i = elapsed / m->period;
    unsigned last = m->hits-1;
    if (presses > 6) presses = 6;
    return elapsed % m->period < m->active && i >= last-presses && i < last;
}

unsigned dante_windows(DanteAction a, unsigned t, bool contact) {
    const DanteMove *m = dante_move(a);
    if (!m || t >= dante_end(m)) return 0;
    if (a == DANTE_MULTI_LOCK || a == DANTE_AIR_PLAY) return DANTE_CHARGING;
    if (a == DANTE_BOLD_MOVE) return t < 5 ? DANTE_SPECIAL | DANTE_HYPER : 0;
    if (t < m->startup) return 0;
    /* Rain Storm cannot replace the grip before the release cue. */
    unsigned first = m->shape == DS_GRIP ? 15 : m->startup;
    unsigned flags = t >= first && t - first < m->follow ? DANTE_FOLLOW : 0;
    if (a == DANTE_LAUNCHER && !contact) flags = 0;
    if (contact && t + 3 < dante_end(m)) flags |= m->cancel;
    return flags;
}

/* Local authored boxes in unscaled gameplay dots, positive y upward. */
static DanteBox mirror(DanteBox b) {
    return (DanteBox){-b.right,b.bottom,-b.left,b.top};
}
DantePose dante_pose(DanteAction a, unsigned t, bool right) {
    const DanteMove *m = dante_move(a);
    DantePose p = {0};
    if (!m || t >= dante_end(m)) return p;
    bool crouch = (a >= DANTE_LOW_LP && a <= DANTE_LOW_HK) || m->shape == DS_CROUCH;
    bool air = (a >= DANTE_AIR_LP && a <= DANTE_AIR_HK) ||
               m->shape == DS_AIR || m->shape == DS_DIVE || m->shape == DS_AIR_CUT;
    p.hurt = crouch ? (DanteBox){-18,0,19,57} : air ? (DanteBox){-16,9,16,81} :
                                                    (DanteBox){-16,0,17,95};
    p.phase = t < m->startup ? DP_STARTUP : DP_RECOVERY;
    if (a == DANTE_MILLION_DOLLARS || a == DANTE_DEVIL_TRIGGER || a == DANTE_DEVIL_MUST_DIE) {
        p.cues |= DC_BLUE;
        if (t<10) p.effect=t<3 ? DE_HALO : t<5 ? DE_DARK : DE_CUTIN;
    }
    if (a == DANTE_AIR_TRICK) {
        if (t<16) p.effect=t<5 ? DE_TRICK_STREAK : t<12 ? DE_TRICK_HIDDEN : DE_TRICK_RETURN;
        if (t==12) p.cues |= DC_WARP;
    }
    if (m->hits && t >= m->startup && t < dante_end(m)-m->recovery) {
        unsigned offset = t-m->startup;
        unsigned i = m->period ? offset/m->period : 0;
        unsigned step = offset-i*m->period;
        p.phase = DP_BETWEEN;
        if (step < m->active) {
            p.phase = DP_ACTIVE;
            p.strike = i+1;
            p.reaction = i+1 == m->hits || m->reaction == DR_LOW ? m->reaction : DR_HIT;
            p.damage = m->damage/m->hits + (i < m->damage % m->hits);
            p.stop = m->stop;
            int extend = step * 2;
            switch (m->shape) {
            case DS_JAB: p.attack = (DanteBox){12,44,54+extend,79}; break;
            case DS_KICK: p.attack = (DanteBox){8,29,65+extend,57}; break;
            case DS_LOW: p.attack = (DanteBox){7,2,60+extend,27}; break;
            case DS_RISE:
                p.attack = (DanteBox){-6,12+step*6,56,84+step*14};
                p.hurt.top = 84; break;
            case DS_AIR_CUT: p.attack = (DanteBox){0,14,59,74}; break;
            case DS_DIVE: p.attack = (DanteBox){5,-18,42+extend,25}; break;
            case DS_THRUST: p.attack = (DanteBox){10,26,83+extend,68}; p.hurt.right=34; break;
            case DS_SWEEP: p.attack = (DanteBox){-8,20,73+extend,88}; break;
            case DS_GRIP: p.attack = (DanteBox){0,14,42,79}; break;
            case DS_SHOT:
                p.attack = (DanteBox){26+step*12,39,66+step*12,63};
                if (a == DANTE_CLAY_PIGEON)
                    p.attack = (DanteBox){18,48+step*12,68,96+step*12};
                if (a == DANTE_COLD_SHOWER)
                    p.attack = (DanteBox){18,0,70+step*10,34};
                if (a == DANTE_HYSTERIC || a == DANTE_MULTI_LOCK_RELEASE)
                    p.attack = (DanteBox){34+step*80,36,126+step*80,72};
                if (a == DANTE_THUNDER_BOLT)
                    p.attack = (DanteBox){44,40,184,69};
                break;
            case DS_COLUMN:
                p.attack = (DanteBox){5,0,57,144+12*i};
                if (a==DANTE_JAM_SESSION) {
                    p.effect=DE_LIGHTNING;
                    if (i+1<m->hits) p.reaction=DR_LIFT;
                }
                break;
            case DS_ICE:
                p.effect=DE_ICE;
                p.attack = (DanteBox){4+22*step,0,100+22*step,64};
                break;
            case DS_RAIN:
                p.attack = a == DANTE_RAIN_STORM ? (DanteBox){-9,-128,37,18}
                                                : (DanteBox){12,0,78,165};
                break;
            case DS_BEAM:
                p.effect=DE_GUNFIRE;
                p.attack = (DanteBox){5,12,640,88};
                break;
            case DS_TAG: p.attack = (DanteBox){5,10,53,70}; break;
            default: break;
            }
            if (step == 0) {
                if (m->shape >= DS_SHOT && m->shape <= DS_ICE) p.cues |= DC_PROJECTILE;
                else if (m->shape == DS_GRIP) p.cues |= DC_GRIP;
                else p.cues |= DC_SWING;
            }
        }
    }
    if (m->shape == DS_GRIP && t == 14) p.cues |= DC_RELEASE;
    if (!right) { p.hurt = mirror(p.hurt); p.attack = mirror(p.attack); }
    return p;
}
