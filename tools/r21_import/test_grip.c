/* Run via test_grip.sh on verified private R21 imports. Exercise the real
   normal throw callbacks, character stepping and grip placement until the
   release event. Isolate collisions, damage, audio, effects and recovery.
   Initial spacing is 80 world units. Wall tests use a fixed stage limit. */
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include "dc/guest_throw.c"
#include "fighter_mods.h"

typedef PLAYER_WORK P;
P pl_work[6];
Uint8 pl_size_tbl[73][4];

const FighterDef *host_fighter_def(int id) { return NULL; }
int host_fighter_owns(const void *p) { return 1; }
int host_fighter_work(int work) { return 0; }
void host_fighter_frame_se_req(P *p, Uint16 code) {}
void host_fighter_anim_voice(P *p, Uint8 g, Uint8 n) {}
void cg_se_req(P *p) {}
void pl_dir_set(P *p) {}
void pl_jump_ret(P *p) { p->routine_1 = PL_NORM; }
void pl_stop_stand_ret(P *p) { p->routine_1 = PL_NORM; }
void scr_excep_set(P *p, Sint8 a, Sint8 b) {}
void nage_hit_set(P *p, VEC3 *v) {}
void catch_gauge_add(P *p) {}
static int strikes, strike_row;
void catch_damage(P *p) { ++strikes; strike_row = p->catch_w->atck_no; }
void hit_mark_set(P *p, VEC3 *v, Uint32 n) {}
void hit_se_req(P *p, Uint8 n) {}
void combo_hit2(P *p, P *e, HIT_DATA *h) {}
void hold_renda_set(P *p, Sint16 no) { p->renda_timer = no; }
void catch_renda_set(P *p, Sint16 no) {}
int catch_renda_ck(P *p) { return 0; }
int hold_renda_ck(P *p) { return 0; }
P *pl_catch_ck(P *p) { return p->target_w; }

void pl_wall_ck(P *p)
{
    p->wall_flag = 0;
    if (p->pos.x > 1245) { p->pos.x = 1245; p->wall_flag = 1; }
    if (p->pos.x < -1245) { p->pos.x = -1245; p->wall_flag = 1; }
}

static unsigned char dat[0x160000] __attribute__((aligned(4)));
static P work(int id)
{
    Uint32 *offset = (void *)dat;
    P p = {0};
    p.pl_type = id;
    p.catch_pos_tbl = (void *)(dat + offset[3]);
    p.char_adrs = (void *)(dat + offset[5]);
    p.char_ofs = 256;
    p.frame_box_tbl = (void *)(dat + offset[6]);
    p.hit_data_tbl = (void *)(dat + offset[8]);
    p.pl_stance = STANCE_STAND;
    p.size_top = 52;
    return p;
}

typedef struct {
    int id;
    const char *name;
    int row[3], ticks[3]; /* ground HK, ground HP, air. Ten hit-stop ticks. */
} Expected;

static const Expected cases[] = {
    {G_TERRY,    "terry",    {103,104,105}, {29, 32,31}},
    {G_KYO,      "kyo",      {117,118,119}, {29, 32,31}},
    {G_IORI,     "iori",     { 95, 96, 97}, {29, 32,31}},
    {G_ROCK,     "rock",     { 74, 73,105}, {45, 57,31}},
    {G_GEESE,    "geese",    {120,121,122}, {29, 32,31}},
    {G_JOE,      "joe",      {114,115,116}, {29, 32,31}},
    {G_HAOHMARU, "haohmaru", { 35, 33, 35}, {44,140,38}},
    {G_RUGAL,    "rugal",    { 36, 33, 35}, {44, 93,32}},
    {G_ZERO,     "zero",     { 36, 37, 38}, {29, 32,31}},
};

static int check(const Expected *c, int move, int right, int forward, int wall)
{
    P w = work(c->id), e = work(c->id);
    int air = move == 2;
    int punch = air ? (c->id == G_HAOHMARU || c->id == G_RUGAL) : move == 1;
    int sign = right ? 1 : -1;
    int turns = 0, side = 1, release = 0, fail = 0;
    int shoulder = c->id == G_HAOHMARU && move == 1;
    int cross = !forward;
    int sword_contacts = 0;
    int held_frames = 0, poses = 0, last_sprite = -1;
    unsigned reactions = 0;
    int exit = right ^ ((c->id == G_HAOHMARU || (c->id == G_RUGAL && move != 1))
                       ? !forward : forward);
    float first = 0, last = 80, height = air ? 300 : 0, dx = 0, dy = 0;
    if (air) w.pl_stance = e.pl_stance = STANCE_AIR;
    w.pos.y = e.pos.y = height;
    w.atck_level = 1;
    w.atck_pk = !punch;
    w.atck_lever = forward ? KEY_FORWARD : KEY_BACK;
    w.pl_dir = w.disp_dir = right;
    e.pl_dir = e.disp_dir = !right;
    w.pos.x = wall * sign * 1165;
    e.pos.x = w.pos.x + 80 * sign;
    w.target_w = &e;
    e.target_w = &w;
    assert(guest_throw_ck(&w) == &e && !w.frame_box);
    w.catch_w = &e;
    e.catch_w = &w;
    strikes = strike_row = 0;
    guest_throw_set(&w, &e);
    int rock = c->id == G_ROCK;
    int original = !air && (rock || c->id == G_RUGAL);
    int group = rock ? 18 : 14;
    int seq = rock ? (punch ? 2 : 3) : (punch ? 55 : 56);
    int cells = 1;
    Sint8 *cell = w.cg_adrs;
    w.routine_1 = PL_CATCH;
    w.act_st = N_CATCH;
    e.routine_1 = PL_CAUGHT;
    e.catch_grip_old = -1;
    for (int t = 0; t < 256; ++t) {
        if (t) {
            if (w.hit_stop) --w.hit_stop;
            else guest_throw(&w);
        }
        if (original) {
            assert(w.char_no.b.grp == group && w.char_no.b.no == seq);
            if (cell != w.cg_adrs) { ++cells; cell = w.cg_adrs; }
        }
        if (e.catch_type) { release = t; break; }
        CATCH_POS (*saved)[128] = w.catch_pos_tbl;
        guest_held(&e);
        assert(w.catch_pos_tbl == saved);
        float gap = (e.pos.x - w.pos.x) * sign;
        if (w.spr_no != last_sprite) { ++poses; last_sprite = w.spr_no; }
        assert(e.char_no.b.no < 32);
        reactions |= 1u << e.char_no.b.no;
        if (air && motions[c->id][move].grips) {
            if (t <= 10) assert(e.char_no.b.no == 13);
            if (fabsf(gap) < 25) assert(e.pos.y - w.pos.y > DOT_Y(38.0f));
            ++held_frames;
        }
        if (c->id == G_JOE && !punch) assert(fabsf(gap) < 111);
        if (c->id == G_JOE && !air && !punch && fabsf(gap) < 30)
            assert(e.pos.y > DOT_Y(34.0f));
        if (!t) first = gap;
        if (air && c->id == G_HAOHMARU) {
            if (t <= 10) assert(gap >= 79 && e.char_no.b.no == 13);
            if (fabsf(gap) < 45) assert(w.pos.y - e.pos.y > DOT_Y(45.0f));
        }
        if (shoulder) {
            if (w.char_no.b.no == 0) {
                assert(gap >= 80 && w.spr_no >= 128 && w.spr_no <= 132);
                if (strikes != sword_contacts) {
                    assert(strikes == sword_contacts + 1 && strike_row == 32);
                    assert(w.spr_no == 130);
                    ++sword_contacts;
                }
            }
            if (forward) assert(gap > 0);
            else if (fabsf(gap) < 50) assert(e.pos.y > DOT_Y(50.0f));
        }
        if (w.hit_stop && (fabsf(gap - first) > .01f || w.disp_dir != right || w.pl_dir != right))
            fail = 1;
        if (gap * side < 0) { ++turns; side = -side; }
        if (fabsf(gap - last) > dx) dx = fabsf(gap - last);
        if (fabsf(e.pos.y - height) > dy) dy = fabsf(e.pos.y - height);
        if (e.pos.y < e.ground_y || fabsf(e.pos.x) > 1245.01f) fail = 1;
        last = gap;
        height = e.pos.y;
    }
    /* A long kick swing can move 55 units in one tick. The old grip
       reversal moved the victim 149 units in Terry's HP throw. */
    if (shoulder) {
        assert((forward ? last : -last) >= 96);
        assert(sword_contacts == 4);
        for (int i = 0; i < 40 && w.routine_1 == PL_CATCH; ++i) {
            guest_throw(&w);
            if (w.routine_2 == 3 && w.routine_1 == PL_CATCH)
                assert(w.spr_no >= 140 && w.spr_no <= 142);
        }
        assert(w.routine_1 == PL_NORM && strikes == 4);
    }
    if (c->id == G_TERRY && move == 0) {
        /* 14/52 releases from shoulder height, with the baked-in
           turnaround cancelled on the last six poses. */
        assert(w.spr_no == 555 && w.disp_dir == exit);
        assert(e.pos.y >= DOT_Y(26.0f));
        assert((forward ? last : -last) >= 90);
        for (int i = 0; i < 60 && w.routine_1 == PL_CATCH; ++i) {
            guest_throw(&w);
            if (w.routine_1 == PL_CATCH)
                assert(w.spr_no >= 555 && w.spr_no <= 560 && w.disp_dir == exit);
        }
        assert(w.routine_1 == PL_NORM);
    }
    if (held_frames) {
        assert(poses >= 7 && __builtin_popcount(reactions) >= 3);
        assert(held_frames == release);
        if (c->id == G_RUGAL) assert(strikes == 1 && strike_row == 75);
        for (int t = 0; t < 90 && w.routine_1 == PL_CATCH; ++t) guest_throw(&w);
        assert(w.routine_1 == PL_NORM && w.pos.y < 300);
    }
    if (c->id == G_GEESE || c->id == G_IORI)
        assert(poses >= 7 && __builtin_popcount(reactions) >= 3);
    fail |= first <= 0 || turns != cross || dx > 56 || dy > 50;
    fail |= release != c->ticks[move] || e.atck_no != c->row[move];
    fail |= e.catch_type != (shoulder ? 3 : c->id == G_JOE && !punch ? 16 : 1) || e.pl_dir != exit;
    /* Repeated flags and Rock's terminal FF cell must not strike twice,
       end early or leave the fighter trapped in recovery. */
    if (original && release) {
        for (int i = 0; i < 80 && w.routine_1 == PL_CATCH; ++i) {
            guest_throw(&w);
            if (cell != w.cg_adrs) { ++cells; cell = w.cg_adrs; }
        }
        assert(w.routine_1 == PL_NORM && e.atck_no == c->row[move]);
        assert(strikes == rock && (!rock || strike_row == (punch ? 104 : 103)));
        assert(cells == (punch ? (rock ? 12 : 25) : 13));
    }
    if (fail)
        fprintf(stderr, "%s %s%cH%c right=%d wall=%d first=%.1f turns=%d "
                "dx=%.1f dy=%.1f tick=%d row=%d mode=%d dir=%d\n",
                c->name, air ? "air " : "", forward ? '6' : '4', punch ? 'P' : 'K', right, wall,
                first, turns, dx, dy, release, e.atck_no, e.catch_type, e.pl_dir);
    return fail;
}

/* Step the actual high and standing counter cells. Their selector ranges
   extend beyond Geese's populated ordinary-throw table. */
static void check_counter(int high, int right, int wall)
{
    P w = work(G_GEESE), e = work(G_GEESE);
    int sign = right ? 1 : -1, impact = 0;
    int first = high ? 31 : 16, last = high ? 42 : 30;
    int previous = first - 1;
    w.pl_dir = w.disp_dir = right;
    w.act_st = N_SPECIAL;
    w.pl_sp_type = 1;
    w.routine_2 = 2;
    w.catch_w = &e;
    e.catch_w = &w;
    e.routine_1 = PL_CAUGHT;
    e.catch_grip_old = -1;
    w.pos.x = wall * sign * 1165;
    e.pos.x = w.pos.x + 80 * sign;
    e.pos.y = high ? 186 : 0;
    pl_char_set(&w, 14, high ? 3 : 4);
    for (int t = 0; t < 120; ++t) {
        int raw = w.cg_rival, grip = LO_BYTE(raw);
        if (grip && grip != previous) {
            assert(grip == previous + 1);
            previous = grip;
        }
        float x = e.pos.x, y = e.pos.y;
        CATCH_POS (*saved)[128] = w.catch_pos_tbl;
        guest_held(&e);
        assert(w.catch_pos_tbl == saved && w.cg_rival == raw);
        assert((e.pos.x - w.pos.x) * sign > 0 && e.pos.y >= e.ground_y);
        assert(fabsf(e.pos.x) <= 1245.01f && fabsf(e.pos.x - x) < 45);
        assert(fabsf(e.pos.y - y) < 50);
        if (impact) assert(e.char_no.b.no == 12);
        int next = w.cg_ctr == 1;
        pl_char_move(&w);
        if (!next) continue;
        if (w.cg_type & 1) {
            assert(previous == last && impact == 1);
            return;
        }
        if (w.cg_type & 2) ++impact;
    }
    assert(0 && "counter did not release");
}

static void check_low_counter(int right, int wall)
{
    P w = work(G_GEESE), e = work(G_GEESE);
    int sign = right ? 1 : -1;
    w.pl_dir = w.disp_dir = right;
    w.act_st = N_SPECIAL;
    w.pl_sp_type = 1;
    w.routine_2 = 2;
    w.catch_w = &e;
    e.catch_w = &w;
    e.routine_1 = PL_CAUGHT;
    e.catch_grip_old = -1;
    w.pos.x = wall * sign * 1165;
    e.pos.x = w.pos.x + 80 * sign;
    pl_char_set(&w, 14, 5);
    for (int t = 0; t < 22; ++t) {
        float x = e.pos.x, y = e.pos.y;
        int grip = w.cg_rival;
        guest_held(&e);
        assert(grip == w.cg_rival && w.disp_dir == right);
        assert(fabsf(e.pos.x - x) < 35 && fabsf(e.pos.y - y) < 40);
        float gap = (e.pos.x - w.pos.x) * sign;
        if (fabsf(gap) < 32) assert(e.pos.y > DOT_Y(48.0f));
        if (t == 21) assert(gap < -75 && e.char_no.b.no == 14);
        pl_char_move(&w);
    }
    assert(w.cg_type & 1);
}

int main(void)
{
    int failures = 0;
    for (unsigned n = 0; n < sizeof cases / sizeof *cases; ++n) {
        char path[64];
        snprintf(path, sizeof path, "%s.dat", cases[n].name);
        FILE *f = fopen(path, "rb");
        assert(f && fread(dat, 1, sizeof dat, f) > 0 && feof(f));
        fclose(f);
        int failed = 0;
        for (int move = 0; move < 3; ++move)
            for (int m = 0; m < 8; ++m)
                failed += check(&cases[n], move, m & 1, !!(m & 2), !!(m & 4));
        if (cases[n].id == G_GEESE) {
            for (int i = 0; i < 8; ++i) check_counter(i & 1, !!(i & 2), !!(i & 4));
            for (int i = 0; i < 4; ++i) check_low_counter(i & 1, !!(i & 2));
            puts("geese high, standing and low counter holds 12/12 passed");
        }
        printf("%s ground and air grips %d/24 passed\n", cases[n].name, 24 - failed);
        failures += failed;
    }
    return failures != 0;
}
