#include "dante_runtime.h"
#include <string.h>

static unsigned direction(uint16_t held) {
    int x = !!(held & KEY_FORWARD) - !!(held & KEY_BACK);
    int y = !!(held & KEY_UP) - !!(held & KEY_DOWN);
    return 5+x+3*y;
}

static void remember(DanteRuntime *s, unsigned d) {
    if (s->count == DANTE_BUFFER) {
        memmove(s->history, s->history+1, DANTE_BUFFER-1);
        --s->count;
    }
    s->history[s->count++] = d;
}

void dante_clear_commands(DanteRuntime *s) {
    s->count = s->previous_edge = s->up_timer = 0;
    s->pending = s->buffered = DANTE_NONE;
    s->pending_button = s->buffered_button = 0;
    s->assist_timer[0] = s->assist_timer[1] = 0;
}

/* Each projectile belongs to one actor and action instance. Consumers key
   the serial by physical work slot, and retire it before installing a new one. */
static void finish(DanteRuntime *s, DanteResult *out) {
    if (s->projectile) out->destroy = s->projectile;
    if (s->captured) out->detach = true;
    s->projectile = s->charge_button = s->clock = s->contacted = 0;
    s->action = DANTE_NONE;
    s->hit = s->confirmed = s->launched = s->captured = s->assist = false;
    s->repeat_twirl = false;
    s->used = s->mash = 0;
}

static void start(DanteRuntime *s, DanteAction a, unsigned buttons, DanteResult *out) {
    uint8_t used = s->used;
    uint8_t mash = s->action == a ? s->mash+1 : 0;
    finish(s,out);
    if (++s->serial == 0) ++s->serial;
    s->action = out->accepted = a;
    s->mash = mash;
    if (a >= DANTE_STAND_LP && a <= DANTE_AIR_HK) {
        unsigned n = (a-DANTE_STAND_LP)%6;
        s->used = used | (1u << n);
    }
    if (a == DANTE_AIR_HIKE) s->jumps++;
    if (a == DANTE_MULTI_LOCK || a == DANTE_AIR_PLAY) s->charge_button = buttons & KEY_PUNCH;
    if (a == DANTE_AIR_RAID) s->flying = true;
    if (a == DANTE_END_AIR_RAID) s->flying = false;
    if (a == DANTE_DEVIL_TRIGGER) s->trigger = DANTE_TRIGGER_TICKS;
    s->count = s->up_timer = 0;
    s->pending = DANTE_NONE;
    s->pending_button = s->previous_edge = 0;
}

static DanteResult sample(DanteRuntime *s, DanteResult out, bool freeze) {
    out.active = s->action;
    out.clock = s->clock;
    out.serial = s->serial;
    out.right = s->captured ? s->grab_right : s->right;
    out.pose = dante_pose(s->action,s->clock,out.right);
    if (out.pose.reaction==DR_GRAB) out.pose.damage=0;
    if (s->action == DANTE_DEVIL_MUST_DIE && !s->confirmed && out.pose.strike > 1)
        out.pose = (DantePose){.hurt=out.pose.hurt,.phase=DP_RECOVERY,.cues=DC_BLUE};
    if (freeze) out.pose.cues &= DC_BLUE;
    if (out.pose.cues & DC_RELEASE) {
        if (!s->captured) out.pose.cues &= ~DC_RELEASE;
        else {
            s->captured=false;
            out.detach=true;
            out.pose.damage=dante_move(s->action)->damage;
            out.pose.reaction=DR_KNOCKDOWN;
        }
    }
    if (out.pose.cues & DC_PROJECTILE) s->projectile = s->serial;
    if (out.destroy) out.pose.cues |= DC_CLEAN;
    out.attached=s->captured;
    return out;
}

DanteResult dante_enter(DanteRuntime *s, DanteAction entry, unsigned choice) {
    DanteResult out = {0};
    if (entry != DANTE_ENTRY && entry != DANTE_WIN && entry != DANTE_TAG_HIT &&
        entry != DANTE_ASSIST_1 && entry != DANTE_ASSIST_2 && entry != DANTE_TEAM_HYPER)
        return out;
    bool assist = entry == DANTE_ASSIST_1 || entry == DANTE_ASSIST_2;
    if (assist && !dante_assist(choice)) return out;
    dante_clear_commands(s);
    DanteAction a = assist ? dante_assist(choice) :
                    entry == DANTE_TEAM_HYPER ? DANTE_MILLION_DOLLARS : entry;
    start(s,a,0,&out);
    s->assist = assist;
    return sample(s,out,false); /* team cost already paid by the point */
}

static unsigned pick(unsigned desired, uint16_t mask) {
    if (mask & (desired == 1 ? KEY_A1 : KEY_A2)) return desired;
    if (mask & (desired == 1 ? KEY_A2 : KEY_A1)) return 3-desired;
    return 0;
}

DanteResult dante_impact(DanteRuntime *s, uint32_t serial, unsigned strike,
                         DanteContact contact, uint16_t targets) {
    DanteResult out = {0};
    if (!strike || s->serial != serial || strike <= s->contacted ||
        (contact != DH_HIT && contact != DH_BLOCK)) return out;
    DantePose p = dante_pose(s->action,s->clock,s->right);
    if (strike != p.strike || (p.reaction == DR_GRAB && contact == DH_BLOCK) ||
        (s->action == DANTE_DEVIL_MUST_DIE && strike > 1 && !s->confirmed)) return out;
    s->contacted = strike;
    s->hit = true; /* includes guarded contact for normal chains */
    if (contact == DH_HIT) {
        s->confirmed = true;
        if (p.reaction == DR_LAUNCH) s->launched = true;
        if (p.reaction == DR_GRAB) {
            s->captured = true;
            s->grab_right = s->right;
            /* A tech or interruption before release cancels the damage. */
            p.damage=0;
        }
        if (p.reaction == DR_SNAP) {
            out.target = pick(s->action == DANTE_SNAP_1 ? 1 : 2,targets);
            if (!out.target) p.reaction = DR_HIT;
        }
        p.cues = DC_IMPACT;
    } else {
        p.damage = 0;
        p.reaction = DR_NONE;
        p.cues = DC_BLOCK;
    }
    out.active = s->action; out.serial = serial; out.clock = s->clock; out.pose = p;
    out.right=s->right; out.attached=s->captured;
    return out;
}

static bool cancelable(const DanteRuntime *s) {
    return s->action == DANTE_DASH_FORWARD || s->action == DANTE_DASH_BACK ||
           s->action == DANTE_SUPER_JUMP || s->action == DANTE_AIR_HIKE;
}

static DanteInput command_input(const DanteRuntime *s, const DanteTick *t, unsigned d) {
    DanteInput in = {
        .count=s->count, .direction=d, .held=t->held, .pressed=t->pressed,
        .released=t->released, .bars=t->bars, .airborne=t->air,
        .devil_trigger=s->trigger>0, .extra_jumps=s->jumps, .flying=s->flying,
        .throwable=t->throwable && !s->action, .opponent_down=t->opponent_down,
        .charge_button=s->charge_button, .available=t->team.present,
        .current=cancelable(s) ? DANTE_NONE : s->action,
        .windows=dante_windows(s->action,s->clock,s->hit),
        .punch_light_used=!!(s->used&1), .kick_light_used=!!(s->used&8),
        .punch_medium_used=!!(s->used&2), .kick_medium_used=!!(s->used&16)
    };
    memcpy(in.history,s->history,s->count);
    if ((s->action == DANTE_AIR_THROW_BACK || s->action == DANTE_AIR_THROW_FORWARD) &&
        !s->confirmed) in.windows = 0;
    if (t->mapped_taunt && (t->pressed & KEY_START)) in.held |= KEY_LK;
    return in;
}

static bool is_hyper(DanteAction a) {
    return a == DANTE_MILLION_DOLLARS || a == DANTE_DEVIL_TRIGGER || a == DANTE_DEVIL_MUST_DIE;
}

static void admit(DanteRuntime *s, const DanteTick *t, DanteAction a, unsigned buttons, DanteResult *out) {
    if (!a || t->bars < dante_bars(a)) return;
    /* The cap limits repeats only. Another weapon can still take over. */
    if (a == s->action && s->mash >= 3) return;
    const DanteTeam *team = &t->team;
    if (team->delay) {
        if (!is_hyper(a) || team->forbidden || !(team->ready & KEY_A1) ||
            !team->work_bit[1] || (team->used_hypers & team->work_bit[1])) return;
        out->delayed = true;
        out->target = 1;
    }
    if (a == DANTE_ASSIST_1 || a == DANTE_ASSIST_2) {
        unsigned bit = a == DANTE_ASSIST_1 ? KEY_A1 : KEY_A2;
        if (team->forbidden || t->super_jump || !(team->assists & bit)) return;
        out->accepted = a;
        out->target = bit == KEY_A1 ? 1 : 2;
        return; /* the point continues the current move */
    }
    if (a == DANTE_TAG_1 || a == DANTE_TAG_2) {
        if (team->forbidden) return;
        unsigned slot = pick(a == DANTE_TAG_1 ? 1 : 2,team->alive);
        if (!slot || !(team->ready & (slot == 1 ? KEY_A1 : KEY_A2))) return;
        out->target = slot;
    }
    if (a == DANTE_TEAM_HYPER) {
        if (team->forbidden || !team->work_bit[0]) return;
        out->team_bits = team->work_bit[0];
        out->spend = 1;
        for (unsigned i=1; i<=2 && out->spend < t->bars; ++i) {
            if (team->ready & (i==1 ? KEY_A1 : KEY_A2)) {
                if (!team->work_bit[i] || (out->team_bits & team->work_bit[i])) continue;
                out->team_bits |= team->work_bit[i];
                out->spend++;
            }
        }
    } else out->spend = dante_bars(a);
    if (a == DANTE_MILLION_DOLLARS_EXTRA) {
        if (s->action == DANTE_MILLION_DOLLARS && s->mash < 6) {
            out->extra = ++s->mash;
            out->accepted = a;
        }
        return;
    }
    if (a >= DANTE_THROW_FORWARD && a <= DANTE_AIR_THROW_BACK && !t->throwable) return;
    if (a == DANTE_TEAM_HYPER) {
        start(s,DANTE_MILLION_DOLLARS,0,out);
        out->accepted=a;
        return;
    }
    start(s,a,buttons,out);
}

static bool roll(const DanteRuntime *s, unsigned d) {
    if (d != 2) return false;
    unsigned prev = 2;
    for (unsigned i=s->count; i>0; --i) {
        unsigned next = s->history[i-1];
        if (next == prev || next == 5) continue;
        if (prev == 1) return next == 4;
        if (next != 1) return false;
        prev = 1;
    }
    return false;
}

static void defense(DanteRuntime *s, const DanteTick *t, unsigned d, DanteResult *out) {
    DanteAction a = DANTE_NONE;
    if (t->defense == DD_GUARD && t->push_ok && (t->pressed & KEY_PUNCH)==KEY_PUNCH)
        a = DANTE_PUSHBLOCK;
    if (t->defense == DD_CAUGHT && t->tech_ok && (t->held & (KEY_FORWARD|KEY_BACK)) &&
        (t->pressed & (KEY_HP|KEY_HK))) a = DANTE_TECH;
    if (t->defense == DD_RECOVER && (t->pressed & KEY_ATCK) && roll(s,d)) a = DANTE_ROLL;
    if (s->action < DANTE_PUSHBLOCK) finish(s,out);
    if (t->defense != DD_RECOVER) dante_clear_commands(s);
    else remember(s,d);
    if (a && !s->action) start(s,a,0,out);
}

/* Arm on a new edge, call only when released within the native 15 ticks.
   A snap motion consumes its assist even if the player lacks the bar. */
static DanteAction calls(DanteRuntime *s, const DanteTick *t, DanteAction a, bool consumed) {
    if (consumed || t->team.forbidden || t->super_jump) {
        s->assist_timer[0]=s->assist_timer[1]=0;
        return a;
    }
    for (unsigned i=0;i<2;i++) {
        unsigned bit=i ? KEY_A2 : KEY_A1;
        if (!(t->team.assists & bit)) s->assist_timer[i]=0;
        else if (s->assist_timer[i] && --s->assist_timer[i] && (t->released & bit)) {
            s->assist_timer[i]=0;
            if (!a) return i ? DANTE_ASSIST_2 : DANTE_ASSIST_1;
        }
        if ((t->pressed & bit) && (t->team.assists & bit)) s->assist_timer[i]=16;
    }
    return a == DANTE_ASSIST_1 || a == DANTE_ASSIST_2 ? DANTE_NONE : a;
}

DanteResult dante_tick(DanteRuntime *s, const DanteTick *t) {
    DanteResult out = {0};
    if (t->paused) return sample(s,out,true);
    unsigned d = direction(t->held);
    if (!t->stopped && s->trigger && !--s->trigger) s->flying=false;
    if (t->interrupt || t->locked) {
        finish(s,&out);
        dante_clear_commands(s);
        s->flying = false;
        if (t->interrupt == DI_RESET || t->interrupt == DI_KO) {
            uint32_t serial=s->serial;
            memset(s,0,sizeof *s); s->serial=serial;
        }
        return sample(s,out,true);
    }
    if (s->defense != t->defense || (s->seen && s->right != t->right))
        dante_clear_commands(s);
    s->defense=t->defense;
    if (s->seen && s->air != t->air) {
        dante_clear_commands(s);
        if ((!t->air && s->action != DANTE_TAG_HIT && !s->assist) || cancelable(s)) finish(s,&out);
        if (!t->air) { s->jumps=0; s->flying=false; }
    }
    s->seen=true; s->right=t->right; s->air=t->air;
    if (!t->stopped && s->action) {
        ++s->clock;
        /* The draw and holster play once. Coalesce fresh taunt edges into one
           pending revolution without changing serial, re-admitting or spending. */
        if (s->action == DANTE_TAUNT && !t->air && !t->defense) {
            if (s->clock < DANTE_TWIRL_END && (t->pressed & KEY_START)) {
                DanteInput repeat = command_input(s,t,d);
                repeat.current = DANTE_NONE;
                if (dante_command(&repeat) == DANTE_TAUNT) s->repeat_twirl = true;
            }
            if (s->clock == DANTE_TWIRL_END && s->repeat_twirl) {
                s->clock = DANTE_TWIRL_BEGIN;
                s->repeat_twirl = false;
            }
        }
        if (s->clock >= dante_end(dante_move(s->action))) finish(s,&out);
    }
    if (t->defense) {
        defense(s,t,d,&out);
        return sample(s,out,t->stopped);
    }
    if (s->assist || s->action >= DANTE_ENTRY) return sample(s,out,t->stopped);
    DanteInput in = command_input(s,t,d);
    unsigned b = t->pressed & KEY_BUTTON;
    unsigned pair = b | (s->previous_edge & t->held);
    bool chord = b && (pair == KEY_PUNCH || pair == KEY_KICK ||
                       pair == (KEY_LP|KEY_HK) || pair == KEY_ASSIST);
    if (chord) in.previous_pressed = s->previous_edge;
    DanteAction a = dante_command(&in);
    bool snap = false;
    if (b & KEY_ASSIST) {
        DanteInput probe = in;
        probe.bars = 1; probe.current = DANTE_NONE; probe.airborne=false;
        DanteAction test = dante_command(&probe);
        snap = test == DANTE_SNAP_1 || test == DANTE_SNAP_2;
    }
    a = calls(s,t,a,snap || pair==KEY_ASSIST);
    /* Like pl_sjump_set, holding up is sufficient on a clean launcher.
       A neutral super jump still needs a recent down and a fresh up. */
    bool launch = (in.windows & DANTE_JUMP) && s->launched && (t->held & KEY_UP);
    if (!t->air && !b && (launch || (!in.current && (t->pressed & KEY_UP) && s->up_timer))) {
        a = DANTE_SUPER_JUMP;
    }
    if (s->up_timer) --s->up_timer;
    if (t->pressed & KEY_DOWN) s->up_timer=15;
    remember(s,d);
    /* Wait one tick before committing a lone attack. Resolve using its
       original stick sample. Paired inputs consume the first edge even if
       the hyper fails, preventing an unintended single-button special. */
    unsigned buttons=b;
    DanteAction old=s->pending;
    unsigned old_button=s->pending_button;
    s->pending=DANTE_NONE; s->pending_button=0;
    s->previous_edge = b;
    bool single = (b & KEY_ATCK) && !(b & (b-1)) && !(t->pressed & KEY_START);
    if (!chord && old && !(t->pressed & KEY_START)) {
        /* For a new edge on the commit tick, parse again below in the
           admitted state. Do not start a second unsolicited free attack. */
        a=old; buttons=old_button;
    } else if (single && !chord) {
        s->pending=a; s->pending_button=b;
        a=DANTE_NONE;
    }
    if (t->stopped) {
        if (a) { s->buffered=a; s->buffered_button=buttons; }
        return sample(s,out,true);
    }
    if (!a && s->buffered) { a=s->buffered; buttons=s->buffered_button; }
    s->buffered=DANTE_NONE; s->buffered_button=0;
    bool buffered_launch = a == DANTE_SUPER_JUMP && s->launched;
    admit(s,t,a,buttons,&out);
    out.launch_jump = buffered_launch && out.accepted == DANTE_SUPER_JUMP;
    if (s->charge_button && !(t->held & s->charge_button)) {
        start(s,s->action == DANTE_AIR_PLAY ? DANTE_AIR_PLAY_RELEASE : DANTE_MULTI_LOCK_RELEASE,0,&out);
    } else if (s->charge_button && s->clock == 45) {
        start(s,s->action == DANTE_AIR_PLAY ? DANTE_AIR_PLAY_RELEASE : DANTE_MULTI_LOCK_RELEASE,0,&out);
    }
    if (old && !chord && single && out.accepted == old) {
        in=command_input(s,t,d);
        s->pending=dante_command(&in);
        s->pending_button=b; s->previous_edge=b;
    }
    return sample(s,out,false);
}

int dante_constrain(int origin, int dx, int left, int right) {
    int64_t x=(int64_t)origin+dx;
    return x<left ? left : x>right ? right : (int)x;
}

DantePlacement dante_place(const DanteResult *event, int owner, int target, int left, int right) {
    DantePlacement p = {.owner=dante_constrain(owner,0,left,right),
                        .target=dante_constrain(target,0,left,right)};
    int facing = event->right ? 1 : -1;
    if (event->pose.cues & DC_WARP) {
        /* Reappear behind the opposing point. Keep the near side if the
           wall leaves less than body separation on the far side. */
        p.owner=dante_constrain(p.target,facing*36,left,right);
        if ((p.owner-p.target)*facing < 28)
            p.owner=dante_constrain(p.target,-facing*36,left,right);
        p.rise=88;
    } else if (event->attached || (event->pose.cues & DC_RELEASE)) {
        /* Keep the pair together at the wall. On a back throw, pass the
           target over the shoulder while lifted, then separate at release. */
        bool back = event->active==DANTE_THROW_BACK || event->active==DANTE_AIR_THROW_BACK;
        int offset = 24;
        if (back && event->clock>=7) offset = event->clock>=11 ? -24 : 24-12*(event->clock-6);
        if (event->attached) p.lift = event->clock<7 ? 8 : event->clock<11 ? 42 : 20;
        else offset = back ? -38 : 38;
        p.target=dante_constrain(p.owner,facing*offset,left,right);
        p.owner=dante_constrain(p.target,-facing*offset,left,right);
    } else if ((event->pose.cues & DC_IMPACT) && event->pose.reaction==DR_TAG) {
        /* A short body check. Transfer lost pushback to the incoming actor. */
        int pushed=dante_constrain(p.target,facing*10,left,right);
        p.owner=dante_constrain(p.owner,(pushed-p.target)-facing*10,left,right);
        p.target=pushed;
    }
    return p;
}
