/* Optional Integration adapter. The private pack uses one cell per action
 * tick in group 7. Never index an older DAT by these offsets. */
#include "dante_moves.h"
enum { DA_OWNER = QUEUED+1, DA_FLIGHT, DA_CONFIRMED, DA_SIDE, DA_MASH, DA_LINK,
       DA_CONTACT, DA_LAST, DA_SPIN, DA_END };
_Static_assert(DA_END <= 28, "slots 28 and above belong to the throw callback");
extern Uint8 pl_taunt_sw[2];

/* These two optional hooks run only in the private Linux damage adapter.
 * Team assists and unrelated attacks keep their normal meter and damage. */
int dv_dante_trigger(const P *p)
{
    return p && p->pl_type == G_DANTE && p->load_type == G_DANTE &&
        p->chain_no == CHAIN_PL && !p->team_no && p->tlocal[TRIGGER] > 0;
}

Float dv_dante_power(const P *p,Float power)
{
    if (!p || p->pl_type != G_DANTE || p->load_type != G_DANTE ||
        p->chain_no != CHAIN_PL || p->team_no) return power;
    if (dv_dante_trigger(p)) power *= 1.125f;
    if (p->act_st == N_SUPER && p->tlocal[ACTION] == DANTE_MILLION_DOLLARS &&
        dante_boosted_shot(p->tlocal[CLOCK],p->tlocal[DA_MASH])) power += 1;
    return power;
}

static unsigned da_cell(const P *p)
{
    const Uint32 *groups = (const Uint32 *)(p->char_adrs+p->char_ofs);
    const Uint32 *seq = (const Uint32 *)(p->char_adrs+groups[p->char_no.b.grp]);
    const Uint8 *first = p->char_adrs + seq[p->char_no.b.no];
    return ((const Uint8 *)p->cg_adrs - first) / sizeof(CHAR_DATA);
}

static void da_tick(P *p)
{
    if (p->tlocal[ACTION] == DANTE_AIR_TRICK && p->tlocal[CLOCK] >= 5 &&
        p->tlocal[CLOCK] < 12 && p->act_st != N_SPECIAL && !p->team_no)
        p->disp_flag = 1;
    if (p->vital_new <= 0 || p->team_no || p->act_st == N_CHANGE ||
        p->routine_1 == PL_DAMAGE || p->routine_1 == PL_CATCH) {
        __builtin_memset(&p->tlocal[DA_OWNER],0,(DA_END-DA_OWNER)*sizeof(Sint32));
        p->tlocal[COUNT] = p->tlocal[EDGE] = p->tlocal[QUEUED] = 0;
        return;
    }
    if (p->act_st == N_SPECIAL && p->pl_sp_type == 1 && p->routine_2 &&
        p->char_no.b.grp == 26 && p->char_no.b.no == 7) {
        unsigned t = da_cell(p);
        if (t < 36 && (p->pl_now_lvbt & KEY_START) &&
            ((p->pl_new_lvbt & KEY_LK) || pl_taunt_sw[p->pl_no & 1]))
            p->tlocal[DA_SPIN] = 1;
        if (t == 35 && p->tlocal[DA_SPIN]) {
            p->tlocal[DA_SPIN] = 0;
            pl_char_set2(p,26,7,15); /* move advances to 16 on this tick */
        }
    } else p->tlocal[DA_SPIN] = 0;
    if (p->tlocal[TRIGGER] <= 1 || p->pl_stance != STANCE_AIR)
        p->tlocal[DA_FLIGHT] = 0;
    /* A launched opponent decelerates sooner than the super jump, then
       bounces on each hit. Match the rise for the next link. Don't
       change the victim's arc, extend stun or follow a retreating guard. */
    P *q = p->target_w;
    if (p->sjump_flag && p->act_st == N_NML_ATCK && p->char_no.b.grp == 7 &&
        p->char_no.b.no >= DANTE_AIR_LP && p->char_no.b.no < DANTE_AIR_HK &&
        q && q->routine_1 == PL_DAMAGE && q->dm_hit_w == p &&
        q->pos.y > q->ground_y && (p->hit_flag & (HR_HIT|HR_GUARD|HR_ARMOR)) == HR_HIT) {
        Float dy = q->pos.y-p->pos.y;
        if (dy > -DOT_Y(80) && dy < DOT_Y(80)) {
            Float speed = q->spd.y + dy*.18f;
            if (speed < -DOT_Y(6)) speed = -DOT_Y(6);
            if (speed > DOT_Y(8)) speed = DOT_Y(8);
            p->spd.y = speed;
        }
    }
    if (dv_dante_trigger(p) && !(p->tlocal[TRIGGER]%45) &&
        vs_sys_w->vs_st == VS_FIGHT && !p->vital_red_wait &&
        !Sys->red_vital_keep && !Sys->share_vital && p->vital_new < p->vital_red)
        ++p->vital_new;
    if (p->act_st == N_STAND && p->tlocal[TRIGGER] > 1 &&
        p->char_no.b.grp == 0)
        pl_char_set(p,8,0);
    if (p->act_st == N_STAND && p->char_no.b.grp == 8 && p->tlocal[TRIGGER] <= 1)
        pl_char_set(p,0,0);
    if (p->act_st == N_JUMP_AIR && p->tlocal[DA_FLIGHT]) {
        /* Keep flight separate from generic fly, which grants an air dash
           and expects a different set of direction-specific sequences. */
        unsigned k = p->pl_sw_new;
        p->spd.y = DOT_Y(3)*(!!(k&KEY_UP)-!!(k&KEY_DOWN));
        p->spd.x = (p->pl_dir ? 1 : -1)*DOT_X(4)*(!!(k&KEY_FORWARD)-!!(k&KEY_BACK));
        if (p->pos.y <= p->ground_y+DOT_Y(18) && p->spd.y < 0) p->spd.y = 0;
        if (p->pos.y >= scr_work.stage_top-DOT_Y(100) && p->spd.y > 0) p->spd.y = 0;
        p->acc.x = p->acc.y = 0;
        if (p->char_no.b.grp != 8) pl_char_set(p,8,1);
    } else if (!p->tlocal[DA_FLIGHT] && p->act_st == N_JUMP_AIR &&
               p->char_no.b.grp == 8) {
        p->acc.y = -DOT_Y(.375f);
        pl_jump_ret(p);
    }
}

static int da_read(P *p, DanteInput *in)
{
    unsigned t = 0;
    p->tlocal[DA_LINK] = 0;
    if (p->act_st == N_NML_ATCK && p->char_no.b.grp == 7 &&
        p->char_no.b.no >= DANTE_STAND_LP && p->char_no.b.no <= DANTE_AIR_HK) {
        in->current = p->char_no.b.no;
        t = da_cell(p);
    } else if ((p->act_st == N_SPECIAL || p->act_st == N_SUPER) &&
               p->routine_2 && p->pl_sp_type >= ATTACK && p->pl_sp_type <= SUPER3 &&
               p->pl_sp_type != ASSIST && p->tlocal[ACTION] >= DANTE_AIR_HIKE &&
               p->tlocal[ACTION] < DANTE_TAUNT) {
        in->current = p->tlocal[ACTION];
        t = p->tlocal[CLOCK];
    }
    if (p->tlocal[DA_LAST] != (int)in->current || !t) p->tlocal[DA_CONTACT] = 0;
    p->tlocal[DA_LAST] = in->current;
    if (in->current && p->tlocal[1] && (p->hit_flag & HR_HIT) &&
        (in->current != DANTE_LAUNCHER || !(p->hit_flag & (HR_GUARD|HR_ARMOR|HR_KIND_MASK))))
        p->tlocal[DA_CONTACT] = 1;
    /* The port keeps a swept opponent in N_DAMAGE until get-up, without
       visiting N_DOWN. Only the owner of this knockdown gets the stomp. */
    P *q = p->target_w;
    if ((in->current == DANTE_LOW_HK || in->current == DANTE_WILD_STOMP) &&
        q && q->routine_1 == PL_DAMAGE && q->dm_hit_w == p &&
        q->pos.y <= q->ground_y+DOT_Y(22) && p->tlocal[1] &&
        (p->hit_flag & (HR_HIT|HR_GUARD|HR_ARMOR)) == HR_HIT)
        in->opponent_down = true;
    in->charge_button = p->tlocal[DA_OWNER];
    in->flying = p->tlocal[DA_FLIGHT] != 0;
    if (in->current) in->windows = dante_windows(in->current,t,p->tlocal[DA_CONTACT]);
    if (in->current == DANTE_BOLD_MOVE && t < 5) in->airborne = false;
    DanteAction a = dante_command(in);
    if (!a && dante_rejected_buttons(in)) p->tlocal[DA_LINK] = -1;
    if ((in->windows & DANTE_CHARGING) &&
        (!(in->held & in->charge_button) || t >= 45))
        a = in->current == DANTE_MULTI_LOCK ? DANTE_MULTI_LOCK_RELEASE : DANTE_AIR_PLAY_RELEASE;
    if (a == DANTE_MILLION_DOLLARS_EXTRA) {
        if (p->tlocal[DA_MASH] < 6) ++p->tlocal[DA_MASH];
        return 0; /* never restart the hyper, reset contact or charge meter */
    }
    if (a < DANTE_AIR_HIKE || a >= DANTE_TAUNT) return 0;
    if (a == in->current && p->tlocal[DA_MASH] >= 3) return 0;
    if (in->current) p->tlocal[DA_LINK] = 1;
    return a;
}

static int da_can_link(P *p)
{
    return p->tlocal[DA_LINK] > 0 && p->routine_1 == PL_NORM &&
           (p->act_st == N_NML_ATCK || p->act_st == N_SPECIAL) &&
           !p->sp_ng_timer && !p->atck_ng_timer && !p->team_no &&
           p->target_w && !p->target_w->fly_screen_flag && p->vital_new > 0;
}

static void da_begin(P *p,int action)
{
    if (p->tlocal[ACTION] == DANTE_BOLD_MOVE && p->act_st == N_SPECIAL &&
        p->tlocal[CLOCK] < 5 && p->pl_stance == STANCE_AIR) {
        p->pl_stance = STANCE_STAND;
        p->pos.y = p->ground_y;
    }
    p->tlocal[DA_LAST] = p->tlocal[DA_CONTACT] = p->tlocal[DA_LINK] = 0;
    p->tlocal[DA_MASH] = p->act_st == N_SPECIAL && p->tlocal[ACTION] == action
                     ? p->tlocal[DA_MASH]+1 : 0;
    p->tlocal[DA_CONFIRMED] = 0;
    p->tlocal[DA_OWNER] = (action == DANTE_MULTI_LOCK) ? KEY_LP :
                        (action == DANTE_AIR_PLAY) ? (p->pl_sw_new & KEY_PUNCH) : 0;
}

/* Return one after seeking recovery. Never alter an opponent, its hit
 * flags, HP or invulnerability. Each pass still requires a real collision. */
static int da_pass(P *p,int n)
{
    if (n < 12 || n >= 72) return 0;
    P *q = p->target_w;
    int phase = (n-12)%6;
    if (!phase) {
        unsigned mask = HR_HIT|HR_ARMOR|HR_GUARD|HR_KIND_MASK;
        if (!q || q->vital_new <= 0 || (p->hit_flag & mask) != HR_HIT ||
            q->routine_1 != PL_DAMAGE || (n>12 && p->tlocal[DA_CONFIRMED] != q->pl_no+1)) {
            p->tlocal[CLOCK] = 72;
            pl_char_set2(p,7,DANTE_DEVIL_MUST_DIE,72);
            return 1;
        }
        p->tlocal[DA_CONFIRMED] = q->pl_no+1;
        int side = p->disp_dir ? 1 : -1;
        Float dest = q->pos.x + side*DOT_X(43);
        if (dest < scr_work.stage_left+DOT_X(30) || dest > scr_work.stage_right-DOT_X(30))
            side = -side;
        p->tlocal[DA_SIDE] = side;
    }
    if (q && q->pl_no+1 == p->tlocal[DA_CONFIRMED] && phase <= 4) {
        Float goal = q->pos.x + p->tlocal[DA_SIDE]*DOT_X(43);
        p->pos.x += (goal-p->pos.x)/(phase < 3 ? 4-phase : 1);
        pl_dir_set(p);
    }
    return 0;
}

static int da_motion(P *p, int a, int n)
{
    Float dir = p->disp_dir ? 1 : -1;
    switch (a) {
    case DANTE_DEVIL_MUST_DIE:
        if (n>=4 && n<=9) p->pos.x += dir*DOT_X(6);
        return da_pass(p,n);
    case DANTE_GRAPPLE:
        if (n>=9 && n<17 && p->target_w && p->target_w->dm_hit_w == p &&
            p->target_w->routine_1 == PL_DAMAGE &&
            (p->hit_flag & (HR_HIT|HR_GUARD|HR_ARMOR)) == HR_HIT) {
            Float gap = (p->target_w->pos.x-p->pos.x)*dir - DOT_X(48);
            if (gap>0) p->target_w->spd.x = -dir*(gap>DOT_X(9) ? DOT_X(9) : gap);
        }
        break;
    case DANTE_MILLION_DOLLARS:
        break;
    case DANTE_DEVIL_TRIGGER:
        p->spd.x = p->spd.y = 0;
        break;
    case DANTE_STINGER_2: case DANTE_REVERB_SHOCK: case DANTE_JET_STREAM:
        if (n>=3 && n<=(a==DANTE_JET_STREAM ? 22 : 10))
            p->pos.x += dir*DOT_X(a==DANTE_JET_STREAM ? 3 : 8);
        break;
    case DANTE_MILLION_STAB: case DANTE_REVOLVER_LIGHT: case DANTE_REVOLVER_HEAVY:
        if (n<18) p->pos.x += dir*DOT_X(2);
        break;
    case DANTE_WEASEL_SHOT:
        if (n<8) p->pos.x -= dir*DOT_X(3);
        break;
    case DANTE_BOLD_MOVE:
        if (n==1) {
            p->pl_stance = STANCE_AIR;
            p->spd.x = dir*DOT_X(4);
            p->spd.y = DOT_Y(6);
            p->acc.y = -DOT_Y(.5f);
        }
        break;
    case DANTE_AIR_TRICK:
        if (n<12 && p->pl_stance == STANCE_AIR) {
            p->spd.y = p->spd.x = 0;
            p->acc.y = -DOT_Y(.375f);
        }
        if (n==5) p->disp_flag = 0;
        if (n==12) p->disp_flag = 1;
        if (n==12 && p->target_w) {
            P *q = p->target_w;
            Float x = q->pos.x+dir*DOT_X(34);
            if (x < scr_work.stage_left+DOT_X(28) || x > scr_work.stage_right-DOT_X(28))
                x = q->pos.x-dir*DOT_X(34);
            p->pos.x = x;
            p->pos.y = q->pos.y+DOT_Y(85);
            if (p->pos.y > scr_work.stage_top-DOT_Y(100))
                p->pos.y = scr_work.stage_top-DOT_Y(100);
            p->pl_stance = STANCE_AIR;
            p->spd.y = p->spd.x = 0;
            p->acc.y = -DOT_Y(.375f);
            pl_dir_set(p);
        }
        break;
    case DANTE_AIR_RAID:
        p->pl_stance = STANCE_AIR;
        p->tlocal[DA_FLIGHT] = 1;
        p->spd.x = p->acc.x = p->acc.y = 0;
        p->spd.y = n<8 && p->pos.y<p->ground_y+DOT_Y(55) ? DOT_Y(8) : 0;
        break;
    case DANTE_END_AIR_RAID:
        p->tlocal[DA_FLIGHT] = 0;
        p->acc.y = -DOT_Y(.375f);
        break;
    case DANTE_VORTEX:
        p->spd.x = dir*DOT_X(n>=4 && n<28 ? 7 : 0);
        p->spd.y = p->acc.y = 0;
        if (n>=28) p->acc.y = -DOT_Y(.375f);
        break;
    case DANTE_RAIN_STORM: case DANTE_SKY_DANCE: case DANTE_THUNDER_BOLT:
        if (n<=16) p->spd.y = 0;
        break;
    case DANTE_KILLER_BEE: case DANTE_HAMMER:
        p->tlocal[DA_FLIGHT] = 0;
        if (n==2) p->spd.x = dir*DOT_X(a==DANTE_HAMMER ? 1 : 5);
        if (n==5) p->spd.y = -DOT_Y(a==DANTE_HAMMER ? 10 : 8);
        p->acc.y = -DOT_Y(.375f);
        break;
    }
    return 0;
}
