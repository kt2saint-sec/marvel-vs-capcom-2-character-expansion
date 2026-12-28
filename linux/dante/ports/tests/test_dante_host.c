/* Host-side dry run. Real facing conversion, throw overlap and team checks.
   No program, ROM, renderer, SDL, asset pack or user input is opened. */
#include <assert.h>
#include <stdio.h>
#include "player.h"
#include "team_match.h"
#include "fighter_roster.h"
#include "dante_host.h"

SYSTEM_WORK SystemWork;
SYSTEM_WORK *Sys=&SystemWork;
VS_SYS_WORK vs_sys_work;
VS_SYS_WORK *vs_sys_w=&vs_sys_work;
Uint8 pl_taunt_sw[2];
static PLAYER_WORK fighters[6];
static TeamLineup lineups[2];
static FRAME_BOX grab={.atck_box2=(Sint16)0x8001,.catch_box=2};
static HIT_BOX boxes[3]={{0},{0,22,0,32},{0,14,0,32}};
static Sint8 meter;
static unsigned checks, frames;
static int protected_victim;

TeamLineup *session_lineup(int side) { return &lineups[side]; }
void training_boxes_throw(const PLAYER_WORK *w,int n) { (void)w; (void)n; }
void training_boxes_check(const PLAYER_WORK *w,int n,int k) { (void)w; (void)n; (void)k; }
int ultimate_routes_protected(const PLAYER_WORK *v) { (void)v; return protected_victim; }
#define CHECK(x) do { ++checks; assert(x); } while(0)
#define P (&fighters[0])
#define E (&fighters[1])

static void setup(int right) {
    vs_sys_work=(VS_SYS_WORK){.vs_st=VS_FIGHT};
    meter=3; protected_victim=pl_taunt_sw[0]=0;
    Sys->partner_free=Sys->partner_ng=0;
    for (int i=0;i<6;++i) {
        int side=i%2;
        PLAYER_WORK *w=&fighters[i];
        *w=(PLAYER_WORK){.work_no=i,.pl_no=side,.team_no=i/2,.be_flag=i<2,
            .pl_type=i?i:DANTE_HOST_ID,.pl_dir=side?!right:right,.vital_new=144,
            .dm_flag=1,.target_w=&fighters[1-side],.gauge_level=&meter,
            .frame_box=&grab,.hit_box_tbl=boxes,.routine_0=PL_FIGHT};
        w->scale.x=w->scale.y=1.0f;
        vs_sys_work.team_w[side][i/2]=w;
        vs_sys_work.be_cnt[side]=1;
        lineups[side].count=3; lineups[side].calls=7;
        lineups[side].member[i/2].id=w->pl_type;
        lineups[side].member[i/2].type=0;
        dante_host_reset(i);
    }
    E->pos.x=right ? 24 : -24;
}

static const DantePort *pad(unsigned word) {
    P->pad_sw.now=word;
    pl_sw_set(P);
    dante_host_observe(P);
    ++frames;
    return dante_host_work(0);
}

static void button(unsigned dir,unsigned b,DanteAction expected) {
    pad(dir|b);
    const DantePort *p=pad(dir);
    CHECK(p->result.accepted==expected);
}

/* Human commands go through pad_sw.now and the unmodified pl_sw_set.
   Only the host's side of jump, dash and guard is supplied by fixtures. */
static void sides(int right) {
    unsigned f=right ? KEY_RIGHT : KEY_LEFT;
    unsigned b=right ? KEY_LEFT : KEY_RIGHT;
    const unsigned dirs[]={KEY_DOWN|b,KEY_DOWN,KEY_DOWN|f};
    for (int mode=0;mode<5;++mode) for (int d=0;d<3;++d) for (int kick=0;kick<2;++kick) {
        setup(right);
        if (mode==1 || mode==2) {
            pad(dirs[d]);
            P->pl_stance=STANCE_AIR;
            pad(dirs[d]);
            if (mode==1) { P->pl_stance=STANCE_STAND; pad(dirs[d]); }
        }
        if (mode==3 || mode==4) {
            pad(mode==3 ? KEY_PUNCH : KEY_PUNCH|b);
            P->act_st=mode==3 ? N_DASH : N_BACK_DASH;
            P->catch_atck_ng_timer=5;
            pad(dirs[d]);
        }
        pad(dirs[d]);
        button(dirs[d],kick?KEY_HK:KEY_HP,mode==2 ? (kick?DANTE_AIR_HK:DANTE_AIR_HP)
                                                  : (kick?DANTE_LOW_HK:DANTE_LAUNCHER));
    }
    for (int air=0;air<2;++air) for(int back=0;back<2;++back) for(int kick=0;kick<2;++kick) {
        setup(right);
        if (air) P->pl_stance=E->pl_stance=STANCE_AIR;
        button(back?b:f,kick?KEY_HK:KEY_HP,air ? (back?DANTE_AIR_THROW_BACK:DANTE_AIR_THROW_FORWARD)
                                              : (back?DANTE_THROW_BACK:DANTE_THROW_FORWARD));
    }
    for(int condition=0;condition<9;++condition) {
        setup(right);
        switch(condition) {
        case 0: E->pos.x=right?180:-180; break;
        case 1: E->nml_catch_ng_timer=2; break;
        case 2: E->act_st=N_GUARD; break;
        case 3: E->pl_stance=STANCE_AIR; break;
        case 4: E->pl_stance=STANCE_DOWN; break;
        case 5: E->routine_1=PL_DAMAGE; break;
        case 6: vs_sys_work.ctrl_flag=CTRL_NO_THROW; break;
        case 7: P->catch_atck_ng_timer=5; break;
        case 8: protected_victim=1; break;
        }
        button(f,KEY_HP,DANTE_STINGER);
    }
    setup(right);
    pad(f); pad(KEY_DOWN); button(f|KEY_DOWN,KEY_HP,DANTE_JAM_SESSION);
    setup(right);
    pad(KEY_DOWN); pad(f|KEY_DOWN); button(f,KEY_HP,DANTE_HYSTERIC);
    setup(right);
    pad(KEY_DOWN); pad(KEY_DOWN|f); P->pl_dir=!right;
    button(b,KEY_HP,DANTE_THROW_FORWARD);
    setup(right);
    pad(0); pad(KEY_LP); pad(0);
    for(int i=0;i<4;++i) pad(0);
    P->em_w=E; E->dm_hit_w=P;
    P->hit_flag=(Sint8)(HR_HIT|HR_GUARD); P->hit_stop=2;
    const DantePort *port=pad(f|KEY_HP);
    CHECK(port->impact.pose.cues==DC_BLOCK);
    CHECK(port->impact.pose.damage==0);
    pad(f); P->hit_stop=0;
    CHECK(pad(f)->result.accepted==DANTE_STINGER);
    CHECK(!port->impact.pose.cues);
    for(int victim=0;victim<6;victim++) {
        setup(right);
        button(KEY_DOWN|f,KEY_HP,DANTE_LAUNCHER);
        for(int i=0;i<8;i++) pad(0);
        P->em_w=E; E->dm_hit_w=P; P->hit_flag=(Sint8)HR_HIT;
        switch(victim) {
        case 1: P->em_w=&fighters[3]; fighters[3].dm_hit_w=P; break;
        case 2: P->em_w=NULL; break;
        case 3: E->dm_hit_w=&fighters[4]; break;
        case 4: P->hit_flag|=HR_ARMOR; break;
        case 5: E->team_no=1; break;
        }
        port=pad(KEY_UP);
        CHECK(port->result.launch_jump==(victim==0));
        CHECK(!!port->impact.pose.damage==(victim==0));
    }
    setup(right);
    P->act_st=N_GUARD; P->guard_timer=6; P->guard_back_flag=20;
    CHECK(pad(b|KEY_PUNCH)->result.accepted==DANTE_PUSHBLOCK);
    setup(right);
    P->act_st=N_AIR_GUARD; P->pl_stance=STANCE_AIR; P->guard_timer=6;
    CHECK(!pad(b|KEY_PUNCH)->result.accepted);
    for (int early=0;early<2;++early) for (int locked=0;locked<2;++locked) {
        setup(right); P->routine_1=PL_CAUGHT; P->catch_w=E;
        P->routine_3=early?1:3; P->escape_timer=3;
        if(locked) P->catch_no=early?CATCH_ESC_NG:CATCH_ESC2_NG;
        CHECK(pad(b|KEY_DOWN|KEY_HK)->result.accepted==(locked?DANTE_NONE:DANTE_TECH));
    }
    setup(right); P->routine_1=PL_CAUGHT; P->catch_w=E; E->hit_stop=1;
    CHECK(!pad(f|KEY_HP)->result.accepted);
    setup(right); P->ukemi_flag=1;
    pad(b); pad(b|KEY_DOWN); CHECK(pad(KEY_DOWN|KEY_LK)->result.accepted==DANTE_ROLL);
    setup(right);
    P->pl_type=60;
    pad(KEY_HP); CHECK(!pad(0)->runtime.serial);
}

/* Native pl_catch_set pairs the works without a body hit. Exercise both
   sides of the pair and the defender's escape, not just DI_TECHED. */
static void throw_contacts(int right) {
    unsigned f=right?KEY_RIGHT:KEY_LEFT;
    unsigned b=right?KEY_LEFT:KEY_RIGHT;
    for (int air=0;air<2;air++) for(int back=0;back<2;back++)
    for (int kick=0;kick<2;kick++) for(int mode=0;mode<7;mode++) {
        setup(right);
        if (air) P->pl_stance=E->pl_stance=STANCE_AIR;
        unsigned dir=back?b:f;
        pad(dir|(kick?KEY_HK:KEY_HP));
        if (mode==6) E->pos.x=right?220:-220;
        const DantePort *p=pad(0); /* release both buttons after one sample */
        DanteAction a=air ? (back?DANTE_AIR_THROW_BACK:DANTE_AIR_THROW_FORWARD)
                          : (back?DANTE_THROW_BACK:DANTE_THROW_FORWARD);
        if (mode==6) { CHECK(!p->result.accepted); continue; }
        CHECK(p->result.accepted==a);
        for (int n=1;n<=3;n++) pad(0);
        CHECK(p->result.pose.reaction==DR_GRAB && !p->result.pose.damage);
        if (mode!=1) {
            P->routine_1=PL_CATCH; E->routine_1=PL_CAUGHT;
            P->catch_w=E; E->catch_w=mode==2 ? &fighters[2] : P;
        }
        if (mode!=0) {
            P->hit_flag=(Sint8)HR_HIT; P->em_w=E; E->dm_hit_w=P;
        }
        pad(0);
        bool linked=mode!=1 && mode!=2;
        CHECK(p->result.attached==linked);
        CHECK((p->impact.pose.reaction==DR_GRAB)==linked && !p->impact.pose.damage);
        int releases=0,detaches=0,damage=0;
        for(int n=5;n<=15;n++) {
            if (mode==3 && n==5) {
                E->act_st=N_ESCAPE;
                P->routine_1=E->routine_1=PL_NORM;
            }
            if (mode==4 && n==14) E->catch_w=NULL; /* last tick escape */
            if (mode==5 && n==10) {
                P->target_w=&fighters[3]; P->catch_w=P->target_w;
                P->target_w->team_no=0; P->target_w->routine_1=PL_CAUGHT;
                P->target_w->catch_w=P; P->target_w->be_flag=1;
            }
            pad(0);
            detaches+=p->result.detach;
            releases+=!!(p->result.pose.cues&DC_RELEASE);
            damage+=p->result.pose.damage;
        }
        CHECK(detaches==linked && releases==(mode==0));
        CHECK(damage==(mode==0?(air?14:16):0));
        CHECK(E->vital_new==144 && !p->runtime.captured);
    }
}

/* Regressions for actions that previously ran only through the pure
   command parser or the runtime. Use raw pad samples including releases.
   Only stance, hit/guard and damage states are injected by the fixture. */
static void wait_for_frame(unsigned frame) {
    const DantePort *p=dante_host_work(0);
    uint32_t serial=p->result.serial;
    CHECK(p->result.active && p->result.clock<=frame);
    while(p->result.clock<frame) {
        unsigned previous=p->result.clock;
        pad(0);
        CHECK(p->result.serial==serial && p->result.clock==previous+1);
    }
}

static void pad_regressions(int right) {
    unsigned f=right ? KEY_RIGHT : KEY_LEFT;
    unsigned b=right ? KEY_LEFT : KEY_RIGHT;
    const DantePort *p=dante_host_work(0);
    /* #14. Neither a whiff nor a preliminary strike grants a launch. */
    setup(right);
    button(KEY_DOWN|f,KEY_HP,DANTE_LAUNCHER);
    wait_for_frame(8); pad(KEY_HP); pad(0);
    CHECK(!p->result.accepted && p->result.active==DANTE_LAUNCHER);
    setup(right);
    button(0,KEY_HP,DANTE_STAND_HP);
    wait_for_frame(8); button(0,KEY_HP,DANTE_SCATTER_SHOT);
    wait_for_frame(4); button(KEY_DOWN|b,KEY_HP,DANTE_PROP_SHREDDER);
    for(int i=0;i<4;i++) {
        wait_for_frame(6+i*4);
        P->em_w=E; E->dm_hit_w=P; P->hit_flag=(Sint8)HR_HIT;
        pad(KEY_UP|f); P->hit_flag=0;
        CHECK(p->impact.pose.strike==i+1);
        CHECK(p->result.launch_jump==(i==3));
    }
    CHECK(p->result.active==DANTE_SUPER_JUMP);

    /* #16. The finisher and the weapon switch use different cancel gates. */
    setup(right); P->pl_stance=STANCE_AIR;
    button(0,KEY_HP,DANTE_AIR_HP); wait_for_frame(8);
    P->em_w=E; E->dm_hit_w=P; P->hit_flag=(Sint8)HR_HIT;
    pad(KEY_HK); P->hit_flag=0;
    CHECK(pad(0)->result.accepted==DANTE_AIR_HK);
    setup(right); P->pl_stance=STANCE_AIR;
    button(0,KEY_HP,DANTE_AIR_HP); wait_for_frame(7);
    button(0,KEY_HP,DANTE_RAIN_STORM); wait_for_frame(5);
    uint32_t storm=p->result.serial;
    pad(KEY_DOWN); pad(KEY_DOWN|f); pad(f|KEY_LK);
    CHECK(pad(0)->result.accepted==DANTE_KILLER_BEE && p->result.destroy==storm);

    /* #21. Global freeze and unfrozen damage ticks are distinct. */
    setup(right); pad(KEY_DOWN); pad(KEY_DOWN|b);
    CHECK(pad(b|KEY_KICK)->result.accepted==DANTE_DEVIL_TRIGGER);
    vs_sys_work.game_stop=1;
    for(int i=0;i<8;i++) pad(0);
    CHECK(p->runtime.trigger==DANTE_TRIGGER_TICKS);
    vs_sys_work.game_stop=0; P->routine_1=PL_DAMAGE;
    for(int i=0;i<8;i++) pad(0);
    CHECK(p->runtime.trigger==DANTE_TRIGGER_TICKS-8);

    /* #23. Pair edges, held buttons and charge ownership. */
    setup(right); pad(KEY_LP); pad(KEY_LIGHT);
    CHECK(p->result.accepted==DANTE_STAND_LP && !p->result.target);
    setup(right); pad(KEY_LK);
    CHECK(pad(KEY_LK|KEY_START)->result.accepted==DANTE_TAUNT);
    setup(right); P->pl_stance=STANCE_AIR;
    pad(KEY_DOWN); pad(KEY_DOWN|f); pad(f|KEY_HP);
    CHECK(pad(KEY_HP)->result.active==DANTE_AIR_PLAY);
    pad(KEY_PUNCH);
    CHECK(pad(KEY_HP)->result.active==DANTE_AIR_PLAY);
    CHECK(pad(0)->result.accepted==DANTE_AIR_PLAY_RELEASE);

    /* #24. Recovery consumes any attack still waiting for a chord. */
    setup(right); pad(KEY_HP); P->ukemi_flag=1; pad(0);
    P->ukemi_flag=0; pad(0);
    CHECK(!p->runtime.pending && !p->result.accepted && !p->result.active);

    /* #25. After three repeats only the same weapon is locked out. */
    setup(right); button(0,KEY_HP,DANTE_STAND_HP); wait_for_frame(8);
    for(int i=0;i<4;i++) {
        button(0,KEY_HP,DANTE_SCATTER_SHOT);
        wait_for_frame(4);
    }
    pad(KEY_HP); CHECK(!pad(0)->result.accepted);
    button(KEY_DOWN|f,KEY_HP,DANTE_PROP_SHREDDER);
}

static void teams(void) {
    for(int order=0;order<2;order++) {
        setup(1);
        if(order) {
            vs_sys_work.team_w[0][1]=&fighters[4];
            vs_sys_work.team_w[0][2]=&fighters[2];
        }
        meter=2;
        const DantePort *p=pad(KEY_ASSIST);
        CHECK(p->result.team_bits==(order?5:3));
        CHECK(p->result.spend==2 && meter==2);
        CHECK(!pad(KEY_ASSIST)->result.spend);
    }
    setup(1);
    lineups[0].calls=5;
    pad(KEY_A1); CHECK(!pad(0)->result.accepted);
    pad(KEY_A2); CHECK(pad(0)->result.accepted==DANTE_ASSIST_2);
    setup(1); fighters[2].ko_flag=1;
    CHECK(pad(KEY_LIGHT)->result.target==2);
    setup(1); lineups[0].count=2;
    CHECK(!pad(KEY_HEAVY)->result.accepted);
    setup(1); pl_taunt_sw[0]=1;
    CHECK(pad(KEY_START)->result.accepted==DANTE_TAUNT);
    setup(1); vs_sys_work.ctrl_flag=CTRL_NO_INPUT;
    pad(KEY_HP); vs_sys_work.ctrl_flag=0;
    CHECK(!pad(0)->result.accepted);
    for (int condition=0;condition<7;condition++) {
        setup(1);
        P->pl_type=20; fighters[2].pl_type=DANTE_HOST_ID;
        P->act_st=N_SUPER; P->delay_flag=1;
        switch (condition) {
        case 1: vs_sys_work.hyper_bit[0]=2; break;
        case 2: fighters[2].ko_flag=1; break;
        case 3: fighters[2].vital_red_wait=1; break;
        case 4: meter=0; break;
        case 5: P->delay_flag=0; break;
        case 6: fighters[2].be_flag=1; break;
        }
        pad(KEY_DOWN); pad(KEY_DOWN|KEY_RIGHT); pad(KEY_RIGHT|KEY_PUNCH);
        const DantePort *reserve=dante_host_work(2);
        CHECK(reserve->result.delayed==(condition==0));
        CHECK(reserve->result.spend==(condition==0));
        CHECK(!P->change_req && !fighters[2].change_req);
        if (!condition) {
            uint32_t serial=reserve->result.serial;
            fighters[2].team_no=0; fighters[2].be_flag=1;
            P->team_no=1; P->be_flag=0;
            vs_sys_work.team_w[0][0]=&fighters[2];
            vs_sys_work.team_w[0][1]=P;
            fighters[2].act_st=N_CHANGE;
            fighters[2].change_type=8;
            for(int n=0;n<21;n++) dante_host_observe(&fighters[2]);
            CHECK(!reserve->result.clock && !reserve->result.spend);
            fighters[2].act_st=N_SUPER;
            dante_host_observe(&fighters[2]);
            CHECK(reserve->result.active==DANTE_MILLION_DOLLARS);
            CHECK(!reserve->result.spend && reserve->result.serial==serial);
            CHECK(!reserve->result.delayed && !reserve->delay);
            CHECK(reserve->result.clock==1);
        }
    }
}

static void lifecycle(void) {
    setup(1);
    P->routine_0=PL_APPEAR;
    vs_sys_work.ctrl_flag=CTRL_NO_INPUT;
    const DantePort *port=pad(KEY_HP);
    CHECK(port->result.active==DANTE_ENTRY);
    for(int i=1;i<=5;i++) CHECK(pad(KEY_HP)->result.clock==i);
    P->routine_0=PL_FIGHT; vs_sys_work.ctrl_flag=0;
    CHECK(!pad(0)->result.active);
    P->act_st=N_CHANGE; P->change_type=9; P->pl_stance=STANCE_AIR;
    CHECK(pad(0)->result.active==DANTE_TAG_HIT);
    for(int i=1;i<=4;i++) CHECK(pad(0)->result.clock==i);
    P->pl_stance=STANCE_STAND;
    CHECK(pad(0)->result.pose.strike==1);
    P->em_w=E; E->dm_hit_w=P; P->hit_flag=(Sint8)HR_HIT;
    pad(0);
    CHECK(port->impact.pose.reaction==DR_TAG && !port->impact.target);
    CHECK(!pad(0)->impact.pose.cues);
    P->act_st=N_WIN; vs_sys_work.ctrl_flag=CTRL_NO_INPUT;
    CHECK(pad(0)->result.active==DANTE_WIN);
    CHECK(pad(KEY_PUNCH)->result.clock==1);
    setup(1);
    CHECK(pad(KEY_ASSIST)->result.spend==3);
    vs_sys_work.team_hyper_flag=1;
    for(int i=1;i<=12;i++) {
        pad(0);
        CHECK(port->result.active==DANTE_MILLION_DOLLARS && !port->result.spend);
    }
    CHECK(port->result.pose.strike==1);
    for(int i=0;i<5;i++) {
        setup(0);
        P->pl_type=60;
        PLAYER_WORK *a=&fighters[2];
        a->pl_type=DANTE_HOST_ID; a->be_flag=1;
        a->pl_personal=i; a->act_st=N_CHANGE; a->change_type=i==4?3:7;
        const DantePort *r=dante_host_work(2);
        pad(KEY_HP); dante_host_observe(a);
        CHECK(!r->result.active);
        dante_host_arrive(a,i==4?DANTE_TEAM_HYPER:DANTE_ASSIST_1);
        if (i==3) { CHECK(!r->result.active); continue; }
        DanteAction move=i==4?DANTE_MILLION_DOLLARS:dante_assist(i);
        CHECK(r->result.active==move && !r->result.spend && !r->result.right);
        a->act_st=i==4?N_SUPER:N_SPECIAL;
        if (i==4) vs_sys_work.team_hyper_flag=1;
        for(int n=1;n<=dante_move(move)->startup;n++) {
            pad(KEY_PUNCH);
            dante_host_observe(a);
            CHECK(r->result.clock==n && !r->result.spend);
        }
        CHECK(r->result.pose.strike==1 && r->runtime.projectile);
        uint32_t serial=r->result.serial;
        if (i==1) a->routine_1=PL_DAMAGE;
        else { a->act_st=N_CHANGE; a->change_type=11; }
        dante_host_observe(a);
        CHECK(!r->result.active && r->result.destroy==serial);
        dante_host_observe(a);
        CHECK(!r->result.destroy);
    }
}

/* Script the pad path first. After admission, a stationary test rectangle
   supplies synthetic body contacts to the port, without applying damage. */
static void training(int right) {
    unsigned f=right ? KEY_RIGHT : KEY_LEFT;
    int sign=right ? 1 : -1;
    static const struct {
        DanteAction move;
        int offset;
        unsigned hits, damage;
    } cases[]={
        {DANTE_CRYSTAL,420,3,12},
        {DANTE_JAM_SESSION,24,10,19},
        {DANTE_MILLION_DOLLARS,420,28,43}
    };
    for (unsigned i=0;i<sizeof cases/sizeof *cases;i++) {
        setup(right);
        E->pos.x=sign*cases[i].offset;
        if (i==1) {
            pad(f); pad(KEY_DOWN); button(KEY_DOWN|f,KEY_HP,DANTE_JAM_SESSION);
        } else {
            pad(KEY_DOWN); pad(KEY_DOWN|f);
            if (!i) button(f,KEY_LK,DANTE_CRYSTAL);
            else CHECK(pad(f|KEY_PUNCH)->result.accepted==DANTE_MILLION_DOLLARS);
        }
        const DantePort *p=dante_host_work(0);
        unsigned hits=0,damage=0,spend=0,cleanup=0,stages=0;
        uint32_t serial=p->result.serial;
        for (int t=0;t<150 && p->result.active;t++) {
            DantePose r=p->result.pose;
            CHECK(p->result.active==cases[i].move && p->result.clock==t);
            spend+=p->result.spend;
            stages |= 1u<<r.effect;
            int x=sign*cases[i].offset;
            int touching=r.strike && r.strike>hits && r.attack.left<=x+14 &&
                         r.attack.right>=x-14 && r.attack.bottom<92 && r.attack.top>0;
            P->em_w=E; E->dm_hit_w=P;
            P->hit_flag=touching ? (Sint8)HR_HIT : 0;
            pad(0);
            if (touching) {
                CHECK(p->impact.pose.cues==DC_IMPACT && p->impact.pose.strike==hits+1);
                ++hits; damage+=p->impact.pose.damage;
                if (i==1) CHECK(p->impact.pose.reaction==(hits<10?DR_LIFT:DR_LAUNCH));
            }
            if (p->result.destroy) {
                CHECK(p->result.destroy==serial); ++cleanup;
            }
        }
        CHECK(!p->result.active && hits==cases[i].hits && damage==cases[i].damage);
        CHECK(spend==(i==2) && meter==3 && E->vital_new==144 && cleanup==1);
        if (i==2) {
            for (int stage=DE_HALO;stage<=DE_GUNFIRE;stage++) CHECK(stages & (1u<<stage));
        } else CHECK(stages & (1u<<(i==1 ? DE_LIGHTNING : DE_ICE)));
        printf("Dante %s %s distance %d: %u fixture hits, %u proposed damage, %u bar requested.\n",
               right?"right":"left",dante_move(cases[i].move)->name,cases[i].offset,hits,damage,spend);
    }
    setup(right);
    pad(KEY_DOWN); pad(0); button(KEY_DOWN,KEY_LK,DANTE_AIR_TRICK);
    for(int t=1;t<=20;t++) {
        const DanteResult *r=&pad(0)->result;
        CHECK(!!(r->pose.cues & DC_WARP)==(t==12));
        if(t==12) {
            DantePlacement normal=dante_place(r,0,sign*24,-300,300);
            CHECK(normal.owner==sign*60 && normal.target==sign*24 && normal.rise==88);
            DantePlacement corner=dante_place(r,0,sign*298,-300,300);
            CHECK(corner.owner==sign*262 && corner.target==sign*298 && corner.rise==88);
            P->hit_stop=1;
            CHECK(!(pad(0)->result.pose.cues & DC_WARP));
            P->hit_stop=0;
            P->pl_dir=!right; P->pl_stance=STANCE_AIR;
        }
    }
    P->pl_stance=STANCE_STAND; pad(KEY_DOWN);
    button(KEY_DOWN|(right?KEY_LEFT:KEY_RIGHT),KEY_HP,DANTE_LAUNCHER);
}

static void spin_inputs(int right,int mapped) {
    setup(right);
    pl_taunt_sw[0]=mapped;
    unsigned held=mapped?0:KEY_LK;
    const DanteResult *r=&pad(held|KEY_START)->result;
    CHECK(r->accepted==DANTE_TAUNT);
    unsigned serial=r->serial;
    for(unsigned i=1;i<98;i++) {
        r=&pad(held|((i==10||i==44)?KEY_START:0))->result;
        CHECK(!r->accepted && r->active==DANTE_TAUNT && r->serial==serial);
        CHECK(r->clock==i-(i>=56?40:i>=36?20:0));
        CHECK(!r->pose.strike && !r->target && meter==3);
    }
    CHECK(!pad(0)->result.active);
}

int main(void) {
    CHECK(!fighter_extra(DANTE_HOST_ID));
    CHECK(!dante_host_work(6));
    sides(0); sides(1); teams(); lifecycle(); training(0); training(1);
    throw_contacts(0); throw_contacts(1);
    pad_regressions(0); pad_regressions(1);
    for(int r=0;r<2;r++) for(int m=0;m<2;m++) spin_inputs(r,m);
    printf("Dante native bridge passed %u checks with %u pad ticks (%zu-bit).\n",checks,frames,8*sizeof(void *));
}
