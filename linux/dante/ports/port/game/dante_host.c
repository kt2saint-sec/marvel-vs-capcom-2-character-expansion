#include "player.h"
#include "team_player.h"
#include "fighter_roster.h"
#include "dante_host.h"

extern Uint8 pl_taunt_sw[2];
_Static_assert((int)DANTE_HOST_ID >= (int)FIGHTER_END, "Reserve Dante outside the live roster");

/* DC simulation storage, not SDL state. Reordering a team never exchanges
   input history between two physical works. */
static DantePort ports[FIGHTER_WORKS];
void dante_host_reset(unsigned work) {
    if (work < FIGHTER_WORKS) ports[work]=(DantePort){0};
}
const DantePort *dante_host_work(unsigned work) {
    return work < FIGHTER_WORKS ? &ports[work] : 0;
}

static DanteTeam team_state(PLAYER_WORK *p) {
    unsigned side = p->pl_no;
    DanteTeam t = {.used_hypers=vs_sys_work.hyper_bit[side]};
    t.forbidden=p->team_ng_timer || vs_sys_work.be_cnt[side]>1 || vs_sys_work.vs_st!=VS_FIGHT;
    t.work_bit[0]=1u << (p->work_no/2);
    bool blocked=false;
    for (int i=0;i<3;i++) {
        PLAYER_WORK *foe=vs_sys_work.team_w[side^1][i];
        if (foe && foe->assist_dm_cnt) blocked=true;
        if (!i) continue;
        unsigned bit=i==1 ? KEY_A1 : KEY_A2;
        if (team_living(foe)) t.targets |= bit;
        PLAYER_WORK *q=vs_sys_work.team_w[side][i];
        if (!team_present(q) || q->work_no>=FIGHTER_WORKS) continue;
        t.work_bit[i]=1u << (q->work_no/2);
        t.present |= bit;
        if (!team_living(q)) continue;
        t.alive |= bit;
        if (q->vital_red_wait || q->be_flag) continue;
        t.ready |= bit;
        if (team_may_assist(q)) t.assists |= bit;
    }
    if (Sys->partner_ng || (blocked && !Sys->partner_free)) t.assists=0;
    return t;
}

static bool tech_open(const PLAYER_WORK *p) {
    if (!p->catch_w || p->catch_w->hit_stop) return false;
    if (p->routine_3 <= 1) return !(p->catch_no & CATCH_ESC_NG);
    return p->routine_3==3 && p->escape_timer>1 && !(p->catch_no & CATCH_ESC2_NG);
}

static bool throw_request(DanteAction action) {
    return action>=DANTE_THROW_FORWARD && action<=DANTE_AIR_THROW_BACK;
}

static DanteTick snapshot(PLAYER_WORK *p, PLAYER_WORK *pad, bool scripted,
                          const DanteRuntime *state) {
    DanteTick t = {
        .held=pad->pl_sw_new, .pressed=pad->pl_sw_now,
        .released=pad->pl_sw_old & ~pad->pl_sw_new,
        .right=!!pad->pl_dir, .air=p->pl_stance==STANCE_AIR,
        .super_jump=!!p->sjump_flag, .stopped=!!p->hit_stop,
        .paused=!!vs_sys_work.game_stop,
        .locked=(vs_sys_work.ctrl_flag & (CTRL_WALK|CTRL_NO_INPUT)) ||
            (vs_sys_work.team_hyper_flag & (1u<<p->pl_no)),
        .mapped_taunt=!!pl_taunt_sw[p->pl_no],
        .team=team_state(pad)
    };
    if (p->gauge_level && *p->gauge_level>0 && *p->gauge_level<=5) t.bars=*p->gauge_level;
    if (pad != p) {
        t.team.delay=true;
        t.locked |= !pad->delay_flag || pad->act_st!=N_SUPER || pad->change_req ||
                    vs_sys_work.team_w[p->pl_no][1]!=p || p->be_flag;
        t.air=false;
        return t;
    }
    if (p->ko_flag || p->vital_new<=0) t.interrupt=DI_KO;
    else if (p->act_st==N_ESCAPE) t.interrupt=DI_TECHED;
    else if ((!scripted && p->team_no) || p->change_req) t.interrupt=DI_TAG_OUT;
    else if (p->routine_1==PL_CAUGHT) {
        t.defense=DD_CAUGHT;
        t.tech_ok=tech_open(p);
    } else if (p->ukemi_flag>0) t.defense=DD_RECOVER;
    else if (p->routine_1==PL_DAMAGE || p->act_st==N_DAMAGE) t.interrupt=DI_HIT;
    else if (p->act_st==N_GUARD || p->act_st==N_AIR_GUARD) {
        t.defense=DD_GUARD;
        t.push_ok=p->guard_timer && p->guard_back_flag>0;
    }
    if (scripted) {
        t.locked=false;
        t.held=t.pressed=t.released=0;
        return t;
    }
    PLAYER_WORK *e=p->target_w;
    t.opponent_down=e && e->pl_stance==STANCE_DOWN;
    /* The command owns the original direction. Recheck target eligibility
       on admission even when the stick has already returned to neutral. */
    bool check_grab=throw_request(state->pending) || throw_request(state->buffered) ||
        ((t.pressed & (KEY_HP|KEY_HK)) && (t.held & (KEY_FORWARD|KEY_BACK)) &&
         !(t.held & (KEY_UP|KEY_DOWN)));
    if (e && p->routine_1==PL_NORM && !p->team_no && !p->hit_stop &&
        !p->catch_atck_ng_timer && !e->catch_ng_timer && !e->ko_flag &&
        check_grab &&
        p->frame_box && e->frame_box && p->hit_box_tbl && e->hit_box_tbl)
        t.throwable=pl_catch_ck(p)==e;
    return t;
}

static bool paired_grip(const PLAYER_WORK *p) {
    const PLAYER_WORK *e=p->target_w;
    return p->routine_1==PL_CATCH && e && p->catch_w==e && e->catch_w==p &&
           e->work_no<FIGHTER_WORKS && e->pl_no!=p->pl_no && !e->team_no &&
           e->be_flag && !e->ko_flag && e->vital_new>0 &&
           e->routine_1==PL_CAUGHT && e->act_st!=N_ESCAPE;
}

static void arrive(DantePort *port, PLAYER_WORK *actor, DanteAction event) {
    port->runtime.right=!!actor->pl_dir;
    port->runtime.air=actor->pl_stance==STANCE_AIR;
    port->runtime.seen=true;
    port->last_hit=(Uint8)actor->hit_flag;
    port->event=event;
    port->delay=false;
    port->impact=(DanteResult){0};
    port->result=dante_enter(&port->runtime,event,(unsigned)actor->pl_personal);
}

/* The callbacks fire on landing. Starting at N_CHANGE admission instead
   would spend the assist's active frames while the partner is offscreen. */
void dante_host_arrive(PLAYER_WORK *actor, DanteAction event) {
    if (!actor || actor->pl_type!=DANTE_HOST_ID || actor->work_no>=FIGHTER_WORKS ||
        actor->pl_no>1 || !actor->team_no || !actor->be_flag || !team_living(actor)) return;
    if (event==DANTE_ASSIST_1) {
        if (!dante_assist((unsigned)actor->pl_personal)) return;
    } else if (event!=DANTE_TEAM_HYPER) return;
    arrive(&ports[actor->work_no],actor,event);
}

void dante_host_tick(DantePort *port, PLAYER_WORK *actor, PLAYER_WORK *commands) {
    if (!port || !actor || !commands || actor->pl_type!=DANTE_HOST_ID ||
        actor->pl_no>1 || actor->pl_no!=commands->pl_no || actor->work_no>=FIGHTER_WORKS ||
        commands->work_no>=FIGHTER_WORKS) return;
    bool delay=actor!=commands;
    DanteAction event=DANTE_NONE;
    if (!delay && !actor->ko_flag && actor->vital_new>0) {
        if (actor->routine_0==PL_APPEAR) event=DANTE_ENTRY;
        else if (actor->routine_1==PL_NORM && actor->act_st==N_WIN) event=DANTE_WIN;
        else if (actor->routine_1==PL_NORM && actor->act_st==N_CHANGE && actor->change_type==9)
            event=DANTE_TAG_HIT;
    }
    if (event && event!=port->event) {
        arrive(port,actor,event);
        return;
    }
    bool partner=actor->team_no && !delay && actor->be_flag &&
                 (port->event==DANTE_ASSIST_1 || port->event==DANTE_TEAM_HYPER) &&
                 !(actor->act_st==N_CHANGE && (actor->change_type==2 || actor->change_type==11));
    bool leaving=port->event && !event && !partner;
    if (!partner) port->event=event;
    if (port->delay!=delay) {
        /* Promotion cannot erase an accepted DHC or recycle a strike ID.
           Never carry the old point's partial command into the new role. */
        dante_clear_commands(&port->runtime);
        port->delay=delay;
        port->last_hit=0;
    }
    bool team_fire=!delay && (vs_sys_work.team_hyper_flag & (1u<<actor->pl_no)) &&
                   port->runtime.action==DANTE_MILLION_DOLLARS;
    DanteTick t=snapshot(actor,commands,event || partner || team_fire,&port->runtime);
    if (leaving && !t.interrupt) t.interrupt=DI_TAG_OUT;
    /* The incoming actor's hyper clock starts when change_hyper lands. */
    if (!delay && actor->act_st==N_CHANGE && actor->change_type==8) t.paused=true;
    unsigned hit=(Uint8)actor->hit_flag;
    port->impact=(DanteResult){0};
    /* pl_catch_set establishes a reciprocal pair. A body-hit bit cannot
       create a grip. Losing either link invalidates a pending release. */
    bool grip=paired_grip(actor);
    if (port->runtime.captured && !t.interrupt &&
        (!grip || port->grabbed_work!=actor->target_w->work_no))
        t.interrupt=DI_TECHED;
    bool resolving=!t.interrupt && !t.defense && !t.locked && !delay && !t.paused;
    if (resolving && port->result.pose.reaction==DR_GRAB) {
        if (grip) {
            port->impact=dante_impact(&port->runtime,port->result.serial,port->result.pose.strike,
                                      DH_HIT,t.team.targets);
            if (port->impact.attached) port->grabbed_work=actor->target_w->work_no;
        }
    }
    /* A held HR_HIT bit belongs to the last resolved contact. Only a new
       body hit can confirm the active slot, never an assist or a shield. */
    else if (resolving &&
        actor->em_w && actor->em_w==actor->target_w && !actor->em_w->team_no &&
        actor->em_w->dm_hit_w==actor && (hit & HR_HIT) &&
        !(port->last_hit & HR_HIT) && !(hit & (HR_KIND_MASK|HR_ARMOR))) {
        port->impact=dante_impact(&port->runtime,port->result.serial,port->result.pose.strike,
            (hit & HR_GUARD) ? DH_BLOCK : DH_HIT,t.team.targets);
    }
    if (!t.paused) port->last_hit=hit;
    port->result=dante_tick(&port->runtime,&t);
}

void dante_host_observe(PLAYER_WORK *p) {
    if (!p || p->pl_no>1 || p->work_no>=FIGHTER_WORKS) return;
    if (p->pl_type==DANTE_HOST_ID)
        dante_host_tick(&ports[p->work_no],p,p);
    if (p->team_no || p->routine_0!=PL_FIGHT) return;
    PLAYER_WORK *next=vs_sys_work.team_w[p->pl_no][1];
    if (next && !next->be_flag && next->pl_type==DANTE_HOST_ID && next->work_no<FIGHTER_WORKS && next!=p)
        dante_host_tick(&ports[next->work_no],next,p);
}
