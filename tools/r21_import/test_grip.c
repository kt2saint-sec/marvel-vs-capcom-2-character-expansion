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
void catch_damage(P *p) {}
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
    {G_ROCK,     "rock",     {103,104,105}, {29, 32,31}},
    {G_GEESE,    "geese",    {120,121,122}, {29, 32,31}},
    {G_JOE,      "joe",      {114,115,116}, {29, 32,31}},
    {G_HAOHMARU, "haohmaru", { 35, 33, 35}, {44,140,38}},
    {G_RUGAL,    "rugal",    { 36, 33, 35}, {30, 40,32}},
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
    int cross = shoulder ? forward : !forward;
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
    guest_throw_set(&w, &e);
    w.routine_1 = PL_CATCH;
    w.act_st = N_CATCH;
    e.routine_1 = PL_CAUGHT;
    e.catch_grip_old = -1;
    for (int t = 0; t < 256; ++t) {
        if (t) {
            if (w.hit_stop) --w.hit_stop;
            else guest_throw(&w);
        }
        if (e.catch_type) { release = t; break; }
        CATCH_POS (*saved)[128] = w.catch_pos_tbl;
        guest_held(&e);
        assert(w.catch_pos_tbl == saved);
        float gap = (e.pos.x - w.pos.x) * sign;
        if (!t) first = gap;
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
    fail |= first <= 0 || turns != cross || dx > 56 || dy > 50;
    fail |= release != c->ticks[move] || e.atck_no != c->row[move];
    fail |= e.catch_type != (shoulder ? 3 : 1) || e.pl_dir != exit;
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
            puts("geese high and standing counter holds 8/8 passed");
        }
        printf("%s ground and air grips %d/24 passed\n", cases[n].name, 24 - failed);
        failures += failed;
    }
    return failures != 0;
}
