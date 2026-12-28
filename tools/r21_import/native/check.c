/* CPU-only test driver. Read prevalidated private inputs, never open an SDL
 * window, create a profile, advance the game loop or install a pack. */
#include <stdio.h>
#include <assert.h>
#include <stdlib.h>
#include "r21_tag.h"
#include "selected.inc"
#define pl_color_set(p,c) ((void)0)
#include "dc/guest_player.c" /* static baseline tag callback */
#undef pl_color_set

P pl_work[6], *Work_chain_top[LIST_MAX];
VS_SYS_WORK vs_sys_work, *vs_sys_w = &vs_sys_work;
static SYSTEM_WORK system_work;
SYSTEM_WORK *Sys = &system_work;
OPTION_WORK option_w;
SCR_WORK scr_work;
static FighterDef def;
const FighterDef *host_fighter_def(int id) { return &def; }
int host_fighter_owns(const void *p) { return 1; }
int host_fighter_work(int work) { return 0; }
void host_fighter_frame_se_req(P *p, Uint16 code) {}
void host_fighter_anim_voice(P *p, Uint8 g, Uint8 n) {}
void cg_se_req(P *p) {}
void Push_work(P *p) { abort(); }
void hit_work_set(P *p) { abort(); }
int scr_in_ck(P *p) { abort(); }
void pl_brake_set(P *p) {}
void pl_land_set(P *p) {}
Uint8 pl_land_ck(P *p) { return 0; }
void act_st_set(P *p, Uint8 action) { p->act_st = action; }
Uint32 Rnd(void) { return 0; } /* same fixed draw as the R21 parser fixture */

static unsigned char dat[0x160000] __attribute__((aligned(4)));
static P work(const R21Fighter *f)
{
    Uint32 *offset = (void *)dat;
    P p = {0};
    p.pl_type = f->host;
    p.char_adrs = (void *)(dat + offset[5]);
    p.char_ofs = 256;
    p.frame_box_tbl = (void *)(dat + offset[6]);
    p.hit_data_tbl = (void *)(dat + offset[8]);
    return p;
}

static void tag_probe(const R21Fighter *f)
{
    P old = work(f), p = work(f);
    int i;
    for (i = 0; i < 120; ++i) {
        tag(&old);
        if (old.atck_no && old.frame_box->atck_box) break;
    }
    assert(i < 120);
    assert(r21_tag_attack(f, &old) == R21_INVALID ||
        (old.char_no.b.grp == f->tag.group && old.char_no.b.no == f->tag.sequence));
    p.pl_type ^= 1;
    assert(r21_tag_frame(f, &p, R21_ENTER) == R21_INVALID);
    p.pl_type = f->host;
    unsigned count = vs_sys_w->atck_cnt[0];
    for (i = 0; i < 120; ++i) {
        assert(r21_tag_frame(f, &p, i ? R21_FLY : R21_ENTER) == 1);
        if (p.atck_no) {
            assert(p.atck_no == f->tag.attack);
            assert(p.hit_data_tbl[p.atck_no].damage == f->tag.damage);
            assert(p.hit_data_tbl[p.atck_no].damage_type == f->tag.reaction);
        }
    }
    assert(p.atck_no && vs_sys_w->atck_cnt[0] == (Uint16)(count + 1));
    printf("tag %s %u/%u/%u -> %u/%u/%u\n", f->name, old.char_no.b.grp,
        old.char_no.b.no, old.atck_no, p.char_no.b.grp, p.char_no.b.no, p.atck_no);
    assert(r21_tag_frame(f, &p, R21_LAND) == 1 && !p.atck_no);
    for (i = 0; i < 240; ++i) {
        int state = r21_tag_frame(f, &p, R21_RECOVER);
        assert(state >= 0 && !p.atck_no);
        if (!state) return;
    }
    assert(0 && "tag recovery timeout");
}

static void commands_probe(const R21Fighter *f, unsigned index, int facing, int air, int ticks)
{
    P p = {0}, victim = {0};
    COM_WORK history = {0};
    p.target_w = &victim;
    p.pl_type = f->host;
    p.act_st = N_NML_ATCK;
    p.pl_dir = facing;
    p.pl_stance = air ? STANCE_AIR : STANCE_STAND;
    p.pos.y = air ? 100 : 0;
    scr_work.stage_top = 1000;
    for (int t = 0; t < ticks; ++t) {
        unsigned value;
        assert(scanf("%u", &value) == 1);
        p.pad_sw.now = value;
        pl_sw_set(&p);
        int ok = r21_poll(f, index, &p, &history);
        assert(ok != R21_INVALID);
        printf("%d,%u,%d,%u,%u ", ok, history.step, history.timer, history.cnt, history.sw);
    }
    putchar('\n');
}

/* Exercise the real guest callback without replacing its behavior. Its IDs
 * are explicitly distinct from both the source selector and CPU template. */
static void haohmaru_probe(const R21Fighter *f)
{
    const int kinds[] = {31, 30, 32, -1, 33, 34};
    for (unsigned i = 0; i < f->count; ++i) {
        const R21Command *r = f->commands + i;
        assert(r->selector < 6 && kinds[r->selector] >= 0);
        for (int bars = 0; bars <= 3; ++bars) {
            P p = {0}, victim = {0};
            Sint8 meter = bars;
            p.target_w = &victim;
            p.pl_type = f->host;
            p.gauge_level = &meter;
            for (int t = 0; t < 3; ++t) {
                p.pad_sw.now = r->words[4+t] | (t == 2 ? (r->bars ? KEY_PUNCH : KEY_LP) : 0);
                pl_sw_set(&p);
                guest_haohmaru_commands(&p);
            }
            assert((p.pl_sp_type == kinds[r->selector]) == (bars >= r->bars));
            if (bars >= r->bars) assert(p.act_st == (r->bars ? N_SUPER : N_SPECIAL));
        }
    }
}

int main(void)
{
    unsigned fighter, index, facing, air, ticks;
    for (unsigned i = 0; i < sizeof(selected)/sizeof(*selected); ++i) {
        const R21Fighter *f = selected[i];
        char path[96];
        snprintf(path, sizeof(path), "%s.dat", f->name);
        FILE *input = fopen(path, "rb");
        assert(input && fread(dat, 1, sizeof(dat), input) == f->bytes);
        fclose(input);
        assert(!r21_matches(f, f->host, f->disc ^ 1, f->bytes, f->crc32));
        assert(!r21_matches(f, f->host ^ 1, f->disc, f->bytes, f->crc32));
        P p = {0};
        COM_WORK cw = {0};
        assert(r21_poll(f, 0, &p, &cw) == R21_INVALID);
        p.pl_type = f->host;
        assert(r21_poll(f, f->count, &p, &cw) == R21_INVALID);
        p.cpu_flag = 1;
        assert(r21_poll(f, 0, &p, &cw) == R21_INVALID);
        tag_probe(f);
        if (f->host == G_HAOHMARU) haohmaru_probe(f);
    }
    while (scanf("%u%u%u%u%u", &fighter, &index, &facing, &air, &ticks) == 5) {
        assert(fighter < sizeof(selected)/sizeof(*selected));
        commands_probe(selected[fighter], index, facing, air, ticks);
    }
    return 0;
}
