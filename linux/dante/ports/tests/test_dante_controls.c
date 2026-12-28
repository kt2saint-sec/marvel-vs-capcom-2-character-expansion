#include "dante_controls.h"

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned checks;
static bool covered[DANTE_COMMAND_COUNT];

static DanteInput pad(const char *dirs, unsigned edge) {
    size_t n = strlen(dirs);
    assert(n && n <= DANTE_BUFFER + 1);
    DanteInput p = {.direction = dirs[n-1] - '0', .count = n-1,
                    .pressed = edge, .held = edge, .available = KEY_ASSIST};
    for (unsigned i = 0; i < p.count; i++) p.history[i] = dirs[i] - '0';
    return p;
}

static void test(DanteInput p, DanteAction want, int line) {
    unsigned char before[sizeof p];
    memcpy(before, &p, sizeof p);
    DanteAction got = dante_command(&p);
    if (got != want) {
        fprintf(stderr, "line %d, facing dir %u, buttons %#x, current %u, got %u wanted %u\n",
                line, p.direction, p.pressed, p.current, got, want);
        abort();
    }
    assert(memcmp(before, &p, sizeof p) == 0);
    assert(dante_command(&p) == got);
    covered[want] = true;
    checks++;
}
#define EXPECT(p, a) test((p), DANTE_##a, __LINE__)
#define PICK(seq, btn, a) EXPECT(pad(seq, btn), a)
#define MATCH(p, a) test((p), (a), __LINE__)

static void normals(void) {
    const unsigned buttons[] = {KEY_LP,KEY_LK,KEY_HP,KEY_HK};
    const DanteAction opening[][4] = {
        {DANTE_STAND_LP, DANTE_STAND_LK, DANTE_STAND_HP, DANTE_STAND_HK},
        {DANTE_LOW_LP, DANTE_LOW_LK, DANTE_LAUNCHER, DANTE_LOW_HK},
        {DANTE_AIR_LP, DANTE_AIR_LK, DANTE_AIR_HP, DANTE_AIR_HK}
    };
    const DanteAction medium[][2] = {
        {DANTE_STAND_MP,DANTE_STAND_MK}, {DANTE_LOW_MP,DANTE_LOW_MK}, {DANTE_AIR_MP,DANTE_AIR_MK}
    };
    for (int pose = 0; pose < 3; ++pose) {
        for (int button = 0; button < 4; ++button) {
            DanteInput p = pad(pose == 1 ? "2" : "5", buttons[button]);
            p.airborne = pose == 2;
            MATCH(p, opening[pose][button]);
            if (button > 1) continue;
            p.current = opening[pose][button];
            EXPECT(p, NONE);
            p.windows = DANTE_CHAIN;
            MATCH(p, medium[pose][button]);
            p.current = medium[pose][button];
            EXPECT(p, NONE);
            p.current = opening[pose][!button];
            MATCH(p, opening[pose][button]);
            p.punch_light_used = p.kick_light_used = true;
            MATCH(p, medium[pose][button]);
            p.punch_medium_used = p.kick_medium_used = true;
            EXPECT(p, NONE);
        }
    }
    for (int d = 1; d <= 3; ++d) {
        DanteInput p = pad("5",KEY_HP);
        p.direction = d;
        p.throwable = true;
        EXPECT(p, LAUNCHER);
        p.pressed = KEY_HK;
        EXPECT(p, LOW_HK);
        p.airborne = true;
        EXPECT(p, AIR_HK);
    }
    PICK("6",KEY_HP,STINGER);
    PICK("6",KEY_HK,STAND_HK);
    for (int b = 2; b < 4; ++b) {
        DanteInput p = pad("6",buttons[b]); p.throwable = true;
        EXPECT(p, THROW_FORWARD);
        p.direction = 4;
        EXPECT(p, THROW_BACK);
        p.airborne = true;
        EXPECT(p, AIR_THROW_BACK);
        p.direction = 6;
        EXPECT(p, AIR_THROW_FORWARD);
        p.opponent_down = true;
        MATCH(p, opening[2][b]);
    }
}

static void powers(void) {
    const struct {const char *motion; unsigned edge, cost; DanteAction expected;} supers[] = {
        {"236",KEY_PUNCH,1,DANTE_MILLION_DOLLARS},
        {"214",KEY_KICK,1,DANTE_DEVIL_TRIGGER},
        {"623",KEY_PUNCH,3,DANTE_DEVIL_MUST_DIE}
    };
    for (unsigned i = 0; i < sizeof supers/sizeof *supers; ++i) {
        DanteInput p = pad(supers[i].motion,supers[i].edge);
        assert(dante_bars(supers[i].expected) == supers[i].cost);
        for (unsigned bars = 0; bars <= 5; ++bars) {
            p.bars = bars;
            MATCH(p, bars < supers[i].cost ? DANTE_NONE : supers[i].expected);
        }
        p.airborne = true; EXPECT(p, NONE);
        p.airborne = false; p.current = DANTE_STAND_LP; EXPECT(p, NONE);
        p.windows = DANTE_HYPER; MATCH(p, supers[i].expected);
        for (int order = 0; order < 2; ++order) {
            p.pressed = p.held & (order ? KEY_LIGHT : KEY_HEAVY);
            p.previous_pressed = p.held ^ p.pressed;
            MATCH(p, supers[i].expected);
        }
        p.pressed = 0; EXPECT(p, NONE);
    }
    DanteInput p = pad("214",KEY_KICK); p.bars = 5; p.devil_trigger = true;
    EXPECT(p, NONE);
    PICK("236", KEY_KICK, NONE);
    PICK("623", KEY_PUNCH, NONE);
    PICK("236", KEY_LP, MULTI_LOCK);
    PICK("236", KEY_HP, HYSTERIC);
    PICK("236", KEY_LK, CRYSTAL);
    PICK("236", KEY_HK, DRIVE);
    PICK("214", KEY_LP, REVERB_SHOCK);
    PICK("214", KEY_HP, JET_STREAM);
    PICK("214", KEY_LK, REVOLVER_LIGHT);
    PICK("214", KEY_HK, REVOLVER_HEAVY);
    PICK("623", KEY_LP, TWISTER);
    PICK("623", KEY_HP, JAM_SESSION);
    PICK("623", KEY_LK, VOLCANO_LIGHT);
    PICK("623", KEY_HK, VOLCANO_HEAVY);
    PICK("252", KEY_HK, AIR_TRICK);
    PICK("222", KEY_HK, LOW_HK);
    PICK("622336", KEY_HP, JAM_SESSION);
    PICK("52355655", KEY_HP, HYSTERIC);
    PICK("2365555", KEY_HP, STAND_HP);
    PICK("26", KEY_HP, STINGER);
    p = pad("623",KEY_HP);
    p.throwable = true; EXPECT(p, JAM_SESSION);
    p.current = DANTE_LAUNCHER; EXPECT(p, NONE);
    p.windows = DANTE_SPECIAL; EXPECT(p, JAM_SESSION);
    p = pad("236",KEY_HP); p.throwable = true; EXPECT(p, HYSTERIC);
    p.airborne = true; EXPECT(p, AIR_PLAY);
    p.devil_trigger = true; EXPECT(p, THUNDER_BOLT);
    p.pressed = KEY_LP; EXPECT(p, AIR_PLAY);
    p.pressed = KEY_LK; EXPECT(p, KILLER_BEE);
    p.pressed = KEY_HK; EXPECT(p, SKY_DANCE);
    p = pad("623",KEY_LK); p.airborne = true; EXPECT(p, AIR_LK);
    p.devil_trigger = true; EXPECT(p, VORTEX);
    p = pad("214",KEY_HK); p.devil_trigger = true; EXPECT(p, AIR_RAID);
    p.airborne = true; p.flying = true; EXPECT(p, END_AIR_RAID);
    p = pad("252",KEY_LK); p.airborne = true; EXPECT(p, AIR_TRICK);
}

static void followups(void) {
#define LINK(first,dir,btn,second) do { \
    DanteInput p = pad(dir,btn); p.current = DANTE_##first; \
    p.airborne = p.current == DANTE_AIR_HP || p.current == DANTE_KILLER_BEE; \
    p.opponent_down = true; EXPECT(p,NONE); \
    p.windows = DANTE_FOLLOW; EXPECT(p,second); \
} while (0)
    LINK(STAND_HP,"5",KEY_HP,SCATTER_SHOT);
    LINK(STAND_HP,"4",KEY_HP,WEASEL_SHOT);
    LINK(LAUNCHER,"5",KEY_HP,CLAY_PIGEON);
    LINK(LOW_HK,"2",KEY_HK,COLD_SHOWER);
    LINK(LOW_HK,"3",KEY_HK,WILD_STOMP);
    LINK(COLD_SHOWER,"2",KEY_HP,PROP_SHREDDER);
    LINK(SCATTER_SHOT,"6",KEY_HP,STINGER_2);
    LINK(CLAY_PIGEON,"2",KEY_HP,PROP_SHREDDER);
    LINK(STINGER,"5",KEY_HP,MILLION_STAB);
    LINK(STINGER_2,"5",KEY_HP,MILLION_STAB);
    LINK(AIR_HP,"5",KEY_HP,RAIN_STORM);
    LINK(MULTI_LOCK_RELEASE,"5",KEY_LP,ACID_RAIN);
    LINK(HYSTERIC,"5",KEY_HP,GRAPPLE);
    LINK(CRYSTAL,"5",KEY_LK,MILLION_CARATS);
    LINK(REVERB_SHOCK,"5",KEY_HP,FIREWORKS);
    LINK(REVOLVER_LIGHT,"5",KEY_HK,CRAZY_DANCE);
    LINK(REVOLVER_HEAVY,"5",KEY_HP,FIREWORKS);
    LINK(JET_STREAM,"5",KEY_HK,CRAZY_DANCE);
    LINK(TWISTER,"5",KEY_LP,TEMPEST);
    LINK(VOLCANO_LIGHT,"5",KEY_LK,BEEHIVE);
    LINK(VOLCANO_HEAVY,"5",KEY_HK,BEEHIVE);
    LINK(KILLER_BEE,"5",KEY_LK,HAMMER);
    LINK(MILLION_DOLLARS,"5",KEY_LK,MILLION_DOLLARS_EXTRA);
#undef LINK
    DanteInput p = pad("5",0);
    p.current = DANTE_MULTI_LOCK; p.windows = DANTE_CHARGING;
    p.held = KEY_LP; EXPECT(p,NONE);
    p.held = 0; p.released = KEY_LP; EXPECT(p,MULTI_LOCK_RELEASE);
    p.current = DANTE_AIR_PLAY; p.airborne = true; p.released = KEY_HP;
    EXPECT(p,AIR_PLAY_RELEASE);
    p.windows = 0; EXPECT(p,NONE);
}

static void movement_and_team(void) {
    PICK("656",0,DASH_FORWARD);
    PICK("454",0,DASH_BACK);
    PICK("6566",0,NONE);
    PICK("555",KEY_PUNCH,DASH_FORWARD);
    PICK("54",KEY_PUNCH,DASH_BACK);
    PICK("2",KEY_KICK,SUPER_JUMP);
    PICK("2",KEY_LP|KEY_HK,BOLD_MOVE);
    PICK("5",KEY_LIGHT,TAG_1);
    PICK("5",KEY_HEAVY,TAG_2);
    PICK("5",KEY_A1,ASSIST_1);
    PICK("5",KEY_A2,ASSIST_2);
    PICK("5",KEY_START|KEY_LK,TAUNT);
    PICK("5",KEY_START,NONE);
    DanteInput held = pad("5", KEY_START);
    held.held |= KEY_LK;
    EXPECT(held,TAUNT);
    held = pad("5", KEY_LK);
    held.held = KEY_LIGHT; held.previous_pressed = KEY_LP;
    EXPECT(held,STAND_LK);
    PICK("5",KEY_ATCK,NONE);
    PICK("236",KEY_A1,NONE);
    DanteInput p = pad("236",KEY_A1);
    p.bars = 1; EXPECT(p,SNAP_1);
    p.pressed = KEY_A2; EXPECT(p,SNAP_2);
    p = pad("5",KEY_ASSIST); EXPECT(p,NONE);
    p.bars = 1; EXPECT(p,TEAM_HYPER);
    p.available = 0; EXPECT(p,TEAM_HYPER);
    p.pressed = KEY_LIGHT; EXPECT(p,NONE);
    p.pressed = KEY_A2; EXPECT(p,NONE);
    assert(dante_assist(0) == DANTE_JAM_SESSION);
    assert(dante_assist(1) == DANTE_CRYSTAL);
    assert(dante_assist(2) == DANTE_WEASEL_SHOT);
    assert(dante_assist(3) == DANTE_NONE);
    p = pad("6",KEY_LP|KEY_HK);
    p.current = DANTE_STINGER; EXPECT(p,NONE);
    p.windows = DANTE_BOLD; EXPECT(p,BOLD_MOVE);
    p = pad("58",0); p.airborne = true;
    EXPECT(p,AIR_HIKE);
    p.extra_jumps = 1; EXPECT(p,NONE);
    p.devil_trigger = true; EXPECT(p,AIR_HIKE);
    p.extra_jumps = 2; EXPECT(p,NONE);
    p.extra_jumps = 0; p.history[0] = 9; EXPECT(p,NONE);
    for (int dt = 0; dt < 2; ++dt) {
        p = pad("656",KEY_PUNCH); p.airborne = true; p.devil_trigger = dt;
        EXPECT(p,NONE);
        p.pressed = 0; EXPECT(p,NONE);
    }
}

int main(void) {
    normals(); powers(); followups(); movement_and_team();
    DanteInput reject = pad("623",KEY_PUNCH);
    for (unsigned bars=0; bars<=5; ++bars) {
        reject.bars = bars;
        assert(dante_rejected_buttons(&reject) == (bars<3 ? KEY_PUNCH : 0));
    }
    reject = pad("236",KEY_PUNCH);
    assert(dante_rejected_buttons(&reject) == KEY_PUNCH);
    reject = pad("214",KEY_KICK);
    assert(dante_rejected_buttons(&reject) == KEY_KICK);
    reject.airborne = true;
    assert(!dante_rejected_buttons(&reject));
    reject = pad("5",KEY_PUNCH);
    assert(!dante_rejected_buttons(&reject));
    reject = pad("623",KEY_HP);
    assert(!dante_rejected_buttons(&reject));
    assert(dante_command(NULL) == DANTE_NONE);
    DanteInput p = pad("623",KEY_HP);
    p.locked = true; EXPECT(p,NONE);
    p.locked = false; p.direction = 0; EXPECT(p,NONE);
    p.direction = 3; p.history[0] = 255; EXPECT(p,NONE);
    p.count = DANTE_BUFFER + 1; EXPECT(p,NONE);
    for (unsigned i = 0; i < DANTE_COMMAND_COUNT; ++i) assert(covered[i]);
    printf("Dante controls passed %u decisions across %d results.\n",checks,DANTE_COMMAND_COUNT);
}
