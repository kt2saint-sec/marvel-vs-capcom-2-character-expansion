/* Press/release scripts run the public tick API from reset. Tests explicitly
   named fixtures inject host collision results or lifecycle events. */
#include "dante_runtime.h"
#include <assert.h>
#include <limits.h>
#include <stdio.h>

static unsigned checks, ticks, frames, receipts;
#define CHECK(x) do { ++checks; if (!(x)) {fprintf(stderr,"%s line %d: %s\n",__func__,__LINE__,#x);assert(0);} } while (0)
typedef struct {
    DanteRuntime state;
    DanteTick port;
    DanteResult result;
    unsigned spent;
} Match;

static Match fresh(void) {
    return (Match){.port={.right=true,.bars=5,.team={
        .present=KEY_ASSIST,.alive=KEY_ASSIST,.ready=KEY_ASSIST,.assists=KEY_ASSIST,
        .targets=KEY_ASSIST,.work_bit={1,2,4}
    }}};
}

static DanteAction step(Match *m, unsigned held) {
    m->port.pressed=held & ~m->port.held;
    m->port.released=m->port.held & ~held;
    m->port.held=held;
    m->result=dante_tick(&m->state,&m->port);
    ++ticks;
    CHECK(m->result.spend<=m->port.bars);
    m->port.bars-=m->result.spend;
    m->spent+=m->result.spend;
    return m->result.accepted;
}

static void wait_ticks(Match *m, unsigned n) { while(n--) step(m,0); }
static DanteAction single(Match *m,unsigned keys) {
    step(m,keys);
    return step(m,keys&KEY_LEVER);
}
#define D KEY_DOWN
#define F KEY_FORWARD
#define B KEY_BACK
#define U KEY_UP
static DanteAction quarter(Match *m,unsigned side,unsigned buttons) {
    step(m,D); step(m,D|side); return step(m,side|buttons);
}
static DanteAction upper(Match *m,unsigned buttons) {
    step(m,F); step(m,D); return step(m,D|F|buttons);
}
static void to(Match *m,unsigned clock) {
    CHECK(m->state.action && m->state.clock<=clock);
    while(m->state.clock < clock) {
        step(m,0);
        CHECK(m->state.action!=DANTE_NONE);
    }
}

static DanteResult contact(Match *m,DanteContact kind) {
    ++receipts;
    return dante_impact(&m->state,m->result.serial,m->result.pose.strike,kind,m->port.team.targets);
}

static void plans(void) {
    for(int a=0;a<DANTE_ACTION_COUNT;++a) {
        const DanteMove *p=dante_move(a);
        CHECK(p && p->name && p->name[0] && dante_end(p)<256 && dante_end(p)>0);
        unsigned slots=0, damage=0, follow=0;
        for(unsigned f=0;f<dante_end(p);++f) {
            ++frames;
            DantePose left=dante_pose(a,f,false),right=dante_pose(a,f,true);
            CHECK(left.attack.left==-right.attack.right && left.attack.right==-right.attack.left);
            CHECK(left.hurt.left==-right.hurt.right && left.hurt.right==-right.hurt.left);
            CHECK(right.hurt.top>right.hurt.bottom && right.hurt.right>right.hurt.left);
            CHECK((right.phase==DP_ACTIVE)==!!right.strike);
            if (right.strike) {
                CHECK(right.damage && right.stop && right.attack.top>right.attack.bottom);
                CHECK(right.attack.right>right.attack.left && right.reaction);
                if (right.strike!=slots) {
                    CHECK(right.strike==slots+1);
                    CHECK(right.cues & (DC_SWING|DC_GRIP|DC_PROJECTILE));
                    ++slots; damage+=right.damage;
                }
            } else CHECK(!right.damage && !right.stop && !right.reaction);
            if (dante_windows(a,f,true)&DANTE_FOLLOW) follow++;
            CHECK(!(dante_windows(a,f,false)&DANTE_CHAIN));
        }
        CHECK(follow==p->follow && slots==p->hits && damage==p->damage);
        CHECK(!dante_windows(a,dante_end(p),true));
        CHECK(!dante_pose(a,dante_end(p),false).strike);
    }
    CHECK(!dante_move(-1) && !dante_move(DANTE_ACTION_COUNT));
}

static void human_inputs(void) {
    for (unsigned bars=0;bars<=5;bars++) for (int order=0;order<3;order++) {
        unsigned first=order==0 ? KEY_PUNCH : order==1 ? KEY_LP : KEY_HP;
        Match m=fresh(); m.port.bars=bars;
        DanteAction a=quarter(&m,F,first);
        if (order) { CHECK(a==DANTE_NONE); a=step(&m,F|KEY_PUNCH); }
        CHECK(a==(bars?DANTE_MILLION_DOLLARS:DANTE_NONE));
        CHECK(m.spent==!!bars);
        for (int i=0;i<6;i++) CHECK(!step(&m,F|KEY_PUNCH));
        CHECK(m.spent==!!bars);
        m=fresh(); m.port.bars=bars;
        a=upper(&m,first);
        if (order) { CHECK(!a); a=step(&m,D|F|KEY_PUNCH); }
        CHECK(a==(bars>=3?DANTE_DEVIL_MUST_DIE:DANTE_NONE));
        CHECK(m.spent==(bars>=3?3u:0u));
    }
    Match m=fresh(); CHECK(single(&m,F|KEY_HP)==DANTE_STINGER);
    to(&m,8);
    CHECK(single(&m,KEY_HP)==DANTE_MILLION_STAB);
    m=fresh(); single(&m,F|KEY_HP); to(&m,20);
    CHECK(!single(&m,KEY_HP));
    m=fresh(); CHECK(single(&m,KEY_HP)==DANTE_STAND_HP);
    to(&m,8); CHECK(single(&m,KEY_HP)==DANTE_SCATTER_SHOT);
    to(&m,4); CHECK(single(&m,D|KEY_HP)==DANTE_PROP_SHREDDER);
    m=fresh(); single(&m,D|KEY_HP); to(&m,8);
    CHECK(!single(&m,KEY_HP)); /* Clay Pigeon needs contact */
    m=fresh(); single(&m,D|KEY_HP); to(&m,8); contact(&m,DH_HIT);
    CHECK(single(&m,KEY_HP)==DANTE_CLAY_PIGEON);
    to(&m,4); CHECK(single(&m,F|KEY_HP)==DANTE_STINGER_2);
    m=fresh(); single(&m,D|KEY_HK); to(&m,8);
    CHECK(single(&m,D|F|KEY_HK)==DANTE_COLD_SHOWER);
    to(&m,4); CHECK(single(&m,D|KEY_HP)==DANTE_PROP_SHREDDER);
    m=fresh(); upper(&m,KEY_HP);
    CHECK(step(&m,0)==DANTE_JAM_SESSION);
    m=fresh(); quarter(&m,F,KEY_LP);
    CHECK(step(&m,KEY_LP)==DANTE_MULTI_LOCK);
    for (unsigned i=0;i<20;i++) CHECK(!step(&m,KEY_LP));
    CHECK(step(&m,0)==DANTE_MULTI_LOCK_RELEASE);
    to(&m,3); CHECK(single(&m,KEY_LP)==DANTE_ACID_RAIN);
    m=fresh(); m.port.air=true; quarter(&m,F,KEY_HP);
    CHECK(step(&m,KEY_HP)==DANTE_AIR_PLAY);
    step(&m,KEY_HP|KEY_LP);
    CHECK(!step(&m,KEY_HP)); CHECK(step(&m,0)==DANTE_AIR_PLAY_RELEASE);
    m=fresh(); quarter(&m,F,KEY_LP); step(&m,KEY_LP);
    for (int n=0;n<44;n++) CHECK(!step(&m,KEY_LP));
    CHECK(step(&m,KEY_LP)==DANTE_MULTI_LOCK_RELEASE);
    m=fresh(); CHECK(quarter(&m,B,KEY_KICK)==DANTE_DEVIL_TRIGGER);
    CHECK(m.spent==1 && (m.result.pose.cues&DC_BLUE));
    wait_ticks(&m,25); CHECK(m.state.trigger && m.state.trigger==DANTE_TRIGGER_TICKS-25);
    m.port.air=true;
    quarter(&m,F,KEY_HP); CHECK(step(&m,0)==DANTE_THUNDER_BOLT);
    wait_ticks(&m,DANTE_TRIGGER_TICKS); CHECK(!m.state.trigger && !m.state.flying);
    m=fresh(); CHECK(quarter(&m,F,KEY_PUNCH)==DANTE_MILLION_DOLLARS);
    to(&m,11);
    for (unsigned i=1;i<=7;i++) {
        DanteAction a=single(&m,KEY_LP);
        CHECK(a==(i<=6 ? DANTE_MILLION_DOLLARS_EXTRA : DANTE_NONE));
        CHECK(m.spent==1 && m.result.active==DANTE_MILLION_DOLLARS);
    }
    m=fresh(); step(&m,D); CHECK(step(&m,U|F)==DANTE_SUPER_JUMP);
    m.port.air=true; step(&m,0); CHECK(step(&m,U)==DANTE_AIR_HIKE);
    wait_ticks(&m,6); CHECK(!step(&m,U));
    for(int i=0;i<2;i++) {
        step(&m,0); CHECK(!step(&m,KEY_PUNCH)); step(&m,0);
        CHECK(!step(&m,F)); step(&m,0); CHECK(!step(&m,F));
    }
    m.port.air=false; step(&m,D|F);
    CHECK(single(&m,D|F|KEY_HP)==DANTE_LAUNCHER);
    m=fresh(); step(&m,F); step(&m,0); CHECK(step(&m,F)==DANTE_DASH_FORWARD);
    CHECK(single(&m,D|F|KEY_HK)==DANTE_LOW_HK);
    m=fresh(); step(&m,KEY_LP);
    CHECK(step(&m,KEY_LIGHT)==DANTE_STAND_LP); CHECK(!m.result.target);
    m=fresh(); CHECK(step(&m,KEY_LIGHT)==DANTE_TAG_1);
    m=fresh(); CHECK(step(&m,KEY_HEAVY)==DANTE_TAG_2);
    m=fresh(); CHECK(step(&m,KEY_START|KEY_LK)==DANTE_TAUNT);
}

static void chains(void) {
    for(int air=0;air<2;air++) for(int low=0;low<2;low++) for(int blocked=0;blocked<2;blocked++) {
        Match m=fresh(); m.port.air=air;
        unsigned base=air?DANTE_AIR_LP:low?DANTE_LOW_LP:DANTE_STAND_LP;
        unsigned order[]={0,3,1,4,2};
        for(unsigned i=0;i<5;i++) {
            unsigned key=i==4?KEY_HP:i%2?KEY_LK:KEY_LP;
            CHECK(single(&m,(low?D|F:0)|key)==base+order[i]);
            to(&m,dante_move(m.state.action)->startup);
            DanteResult r=contact(&m,blocked?DH_BLOCK:DH_HIT);
            CHECK(r.pose.cues==(blocked?DC_BLOCK:DC_IMPACT));
            CHECK(!contact(&m,DH_HIT).pose.cues);
        }
    }
    Match m=fresh(); single(&m,KEY_LP); to(&m,5);
    CHECK(!single(&m,KEY_LK)); /* whiff */
    CHECK(!quarter(&m,F,KEY_PUNCH));
    m=fresh(); single(&m,KEY_LP); to(&m,4); contact(&m,DH_HIT);
    CHECK(quarter(&m,F,KEY_PUNCH)==DANTE_MILLION_DOLLARS);
    m=fresh(); single(&m,KEY_LK); to(&m,5); contact(&m,DH_BLOCK);
    upper(&m,KEY_HP); CHECK(step(&m,0)==DANTE_JAM_SESSION);
    m=fresh(); m.port.air=true;
    single(&m,KEY_LP); to(&m,4); contact(&m,DH_HIT);
    quarter(&m,F,KEY_LK); CHECK(step(&m,0)==DANTE_KILLER_BEE);
    to(&m,5); CHECK(single(&m,KEY_LK)==DANTE_HAMMER);
    m.port.air=false; CHECK(!step(&m,0) && !m.state.action);
    m=fresh(); single(&m,F|KEY_HP); to(&m,9); contact(&m,DH_BLOCK);
    CHECK(step(&m,KEY_LP|KEY_HK)==DANTE_BOLD_MOVE);
    upper(&m,KEY_HP); CHECK(step(&m,0)==DANTE_JAM_SESSION);
    /* Adapt the observed launcher and four air contacts to four buttons. */
    m=fresh(); CHECK(single(&m,D|KEY_HP)==DANTE_LAUNCHER);
    to(&m,8); CHECK(contact(&m,DH_HIT).pose.reaction==DR_LAUNCH);
    CHECK(step(&m,U|F)==DANTE_SUPER_JUMP && m.result.launch_jump);
    m.port.air=true; m.port.super_jump=true; step(&m,0);
    const unsigned keys[]={KEY_LP,KEY_LP,KEY_HP,KEY_HK};
    const DanteAction air_route[]={DANTE_AIR_LP,DANTE_AIR_MP,DANTE_AIR_HP,DANTE_AIR_HK};
    for(int i=0;i<4;i++) {
        CHECK(single(&m,keys[i])==air_route[i]);
        to(&m,dante_move(air_route[i])->startup);
        CHECK(contact(&m,DH_HIT).pose.reaction==(i==3?DR_KNOCKDOWN:DR_HIT));
    }
    CHECK(!single(&m,KEY_LP));
    m=fresh(); m.port.air=true;
    single(&m,KEY_HP); to(&m,7);
    CHECK(single(&m,KEY_HP)==DANTE_RAIN_STORM);
    to(&m,5); quarter(&m,F,KEY_LK);
    CHECK(step(&m,0)==DANTE_KILLER_BEE && m.result.destroy);
    to(&m,5); CHECK(single(&m,KEY_LK)==DANTE_HAMMER);
}

static void team_and_contact_fixtures(void) {
    for(int n=0;n<2;n++) {
        unsigned assist=n?KEY_A2:KEY_A1;
        Match m=fresh();
        CHECK(!step(&m,assist));
        for(int i=1;i<15;i++) CHECK(!step(&m,assist));
        CHECK(step(&m,0)==(n?DANTE_ASSIST_2:DANTE_ASSIST_1));
        m=fresh(); for(int i=0;i<16;i++) step(&m,assist);
        CHECK(!step(&m,0));
        m=fresh(); m.port.bars=0; CHECK(!quarter(&m,F,assist)); CHECK(!step(&m,0));
        m=fresh(); m.port.team.assists=0;
        CHECK(quarter(&m,F,assist)==(n?DANTE_SNAP_2:DANTE_SNAP_1));
        CHECK(m.spent==1); to(&m,8);
        CHECK(contact(&m,DH_HIT).target==1+n);
        m=fresh(); quarter(&m,F,assist); to(&m,8);
        CHECK(!contact(&m,DH_BLOCK).target);
        m=fresh(); quarter(&m,F,assist); to(&m,8);
        m.port.team.targets=0;
        CHECK(contact(&m,DH_HIT).pose.reaction==DR_HIT);
    }
    for(int n=0;n<3;n++) {
        Match m=fresh();
        DanteResult r=dante_enter(&m.state,DANTE_ASSIST_1,n);
        CHECK(r.active==dante_assist(n));
        CHECK(!r.spend);
        to(&m,dante_move(r.active)->startup);
        CHECK(m.result.pose.strike==1);
        wait_ticks(&m,70); CHECK(!m.state.assist && !m.state.action && !m.state.projectile);
    }
    for(int bars=0;bars<=5;++bars) {
        Match m=fresh(); m.port.bars=bars;
        CHECK(step(&m,KEY_ASSIST)==(bars?DANTE_TEAM_HYPER:DANTE_NONE));
        CHECK(m.spent==(bars>3?3u:(unsigned)bars));
        dante_enter(&m.state,DANTE_TEAM_HYPER,0);
        CHECK(m.state.action==DANTE_MILLION_DOLLARS);
        CHECK(!step(&m,0) && !m.result.spend);
    }
    Match m=fresh(); dante_enter(&m.state,DANTE_ENTRY,0);
    CHECK(!single(&m,KEY_HP)); wait_ticks(&m,65); CHECK(!m.state.action);
    dante_enter(&m.state,DANTE_WIN,0); CHECK(!single(&m,KEY_LP));
    m=fresh(); dante_enter(&m.state,DANTE_TAG_HIT,0);
    to(&m,5); DanteResult tag=contact(&m,DH_HIT);
    CHECK(tag.pose.reaction==DR_TAG && !tag.target && !tag.spend);
    CHECK(!contact(&m,DH_HIT).pose.damage);
    for (int right=0;right<2;right++) {
        m=fresh(); m.port.right=right; m.port.throwable=true;
        CHECK(single(&m,B|KEY_HK)==DANTE_THROW_BACK);
        to(&m,3); CHECK(!contact(&m,DH_BLOCK).pose.cues);
        CHECK(contact(&m,DH_HIT).pose.reaction==DR_GRAB);
        to(&m,14); CHECK(m.result.pose.cues&DC_RELEASE);
        CHECK(dante_constrain(right?295:-295,right?18:-18,-300,300)==(right?300:-300));
    }
    m=fresh(); m.port.throwable=true;
    single(&m,F|KEY_HK); to(&m,3); contact(&m,DH_HIT);
    m.port.interrupt=DI_TECHED; step(&m,0);
    CHECK(!m.state.captured && !m.state.action && !m.result.pose.cues && m.result.detach);
    CHECK(!m.result.pose.damage);
    step(&m,0); CHECK(!m.result.detach);
    m=fresh(); m.port.throwable=true;
    single(&m,F|KEY_HP); to(&m,14); CHECK(!(m.result.pose.cues&DC_RELEASE));
}

static void corners(void) {
    for(int right=0;right<2;++right) {
        int dir=right?1:-1;
        Match m=fresh(); m.port.right=right;
        dante_enter(&m.state,DANTE_TAG_HIT,0); to(&m,5);
        DanteResult r=contact(&m,DH_HIT);
        DantePlacement p=dante_place(&r,dir*275,dir*299,-300,300);
        CHECK(p.target==dir*300 && p.owner==dir*266 && !p.lift);
        p=dante_place(&r,0,dir*24,-300,300);
        CHECK(p.target==dir*34 && !p.owner && !p.lift);
        for(int air=0;air<2;air++) for(int back=0;back<2;back++) {
            m=fresh(); m.port.right=right; m.port.air=air; m.port.throwable=true;
            single(&m,(back?B:F)|KEY_HP); to(&m,3);
            r=contact(&m,DH_HIT);
            CHECK(r.attached && !r.detach && !r.pose.damage);
            int sign=back?-dir:dir;
            p=dante_place(&r,sign*296,sign*298,-300,300);
            m.port.right=!right; /* target crossover must not reverse release */
            for(int f=4;f<=14;f++) {
                step(&m,0);
                p=dante_place(&m.result,p.owner,p.target,-300,300);
                CHECK(p.owner>=-300 && p.owner<=300 && p.target>=-300 && p.target<=300);
                CHECK(m.result.attached==(f<14) && m.result.detach==(f==14));
                CHECK((p.lift>0)==(f<14));
            }
            CHECK(p.target-p.owner==sign*38 && !m.state.captured);
            CHECK(m.result.pose.damage==(air?14:16) && m.result.pose.reaction==DR_KNOCKDOWN);
            m.port.stopped=true;
            CHECK(!step(&m,0) && !m.result.pose.damage && !m.result.detach);
            m.port.stopped=false;
            step(&m,0); CHECK(!m.result.detach && !(m.result.pose.cues&DC_RELEASE));
        }
    }
}

static void interrupts(void) {
    for (int reason=DI_HIT;reason<=DI_TECHED;reason++) {
        Match m=fresh();
        upper(&m,KEY_HP); step(&m,0); to(&m,11);
        uint32_t id=m.state.serial; CHECK(m.state.projectile==id);
        m.port.stopped=true;
        for(int i=0;i<6;i++) {
            step(&m,0); CHECK(m.state.clock==11 && !(m.result.pose.cues & DC_PROJECTILE));
        }
        m.port.interrupt=reason; step(&m,0);
        CHECK(m.result.destroy==id && !m.state.action && !m.state.projectile);
        CHECK(!dante_impact(&m.state,id,1,DH_HIT,KEY_ASSIST).pose.damage);
        step(&m,0); CHECK(!m.result.destroy);
    }
    Match m=fresh(); upper(&m,KEY_PUNCH); to(&m,10); contact(&m,DH_BLOCK);
    to(&m,16); CHECK(!m.result.pose.strike);
    m=fresh(); upper(&m,KEY_PUNCH); to(&m,10); contact(&m,DH_HIT);
    to(&m,16); CHECK(m.result.pose.strike==2);
    m=fresh(); m.port.stopped=true; quarter(&m,F,KEY_PUNCH);
    CHECK(!m.spent);
    m.port.stopped=false; CHECK(step(&m,0)==DANTE_MILLION_DOLLARS);
    CHECK(m.spent==1); CHECK(!step(&m,0) && m.spent==1);
    m=fresh(); single(&m,D|KEY_HP); to(&m,8); contact(&m,DH_HIT);
    step(&m,D); CHECK(step(&m,U)==DANTE_SUPER_JUMP && m.result.launch_jump);
    m=fresh(); step(&m,KEY_HP); m.port.interrupt=DI_HIT; step(&m,0);
    m.port.interrupt=DI_NONE; CHECK(!step(&m,0) && !m.state.action);
    m=fresh(); step(&m,D); step(&m,D|F); m.port.locked=true; step(&m,F);
    m.port.locked=false; CHECK(single(&m,KEY_HP)==DANTE_STAND_HP);
    CHECK(dante_constrain(INT_MAX,INT_MAX,-1,1)==1);
    CHECK(dante_constrain(INT_MIN,INT_MIN,-1,1)==-1);
}

/* Test the first and last legal button samples independently of the
   one-tick chord delay. These fixtures skip the route into the source move. */
static void branch_windows(void) {
    static const struct {
        DanteAction from, into;
        unsigned keys, first, last;
    } routes[] = {
#define ROUTE(a,b,k,l,h) {DANTE_##a,DANTE_##b,k,l,h}
#include "dante_followups.inc"
#undef ROUTE
    };
    for (unsigned i=0;i<sizeof routes/sizeof *routes;i++) {
        DanteAction a=routes[i].from;
        for (unsigned f=routes[i].first-1;f<=routes[i].last+1;f++) {
            Match m=fresh();
            m.state.action=a; m.state.serial=1; m.state.clock=f-1;
            m.state.hit=m.state.confirmed=true;
            m.port.air=a==DANTE_AIR_HP || a==DANTE_AIR_THROW_FORWARD ||
                       a==DANTE_AIR_THROW_BACK || a==DANTE_KILLER_BEE || a==DANTE_RAIN_STORM;
            m.port.opponent_down=true;
            CHECK(!step(&m,routes[i].keys));
            Match interrupted=m;
            interrupted.port.interrupt=DI_HIT;
            CHECK(!step(&interrupted,0) && !interrupted.state.action && !interrupted.state.pending);
            CHECK(step(&m,0)==(f>=routes[i].first && f<=routes[i].last ? routes[i].into : DANTE_NONE));
        }
    }
    Match m=fresh();
    single(&m,KEY_HP); to(&m,8);
    for(int n=0;n<4;n++) {
        CHECK(single(&m,KEY_HP)==DANTE_SCATTER_SHOT);
        to(&m,4);
    }
    CHECK(!single(&m,KEY_HP)); /* fourth repeat is capped */
    CHECK(single(&m,D|KEY_HP)==DANTE_PROP_SHREDDER);
}

static void transitions(void) {
    Match m=fresh();
    step(&m,KEY_HP);
    m.port.defense=DD_RECOVER; step(&m,0);
    m.port.defense=DD_NONE;
    CHECK(!step(&m,0) && !m.state.action);
    m=fresh(); step(&m,B); step(&m,D|B);
    m.port.defense=DD_RECOVER;
    CHECK(!step(&m,D|KEY_LK)); /* must roll entirely inside recovery */
    m=fresh(); CHECK(quarter(&m,B,KEY_KICK)==DANTE_DEVIL_TRIGGER);
    m.port.defense=DD_GUARD; m.port.push_ok=true;
    CHECK(step(&m,KEY_PUNCH)==DANTE_PUSHBLOCK);
    wait_ticks(&m,12);
    CHECK(!m.state.action && m.state.trigger==DANTE_TRIGGER_TICKS-13);
    for (int i=0;i<3;i++) for(int stagger=0;stagger<3;stagger++) {
        m=fresh();
        if (!i) m.port.bars=0;
        if (i==1) m.port.air=true;
        if (i==2) m.port.team.forbidden=true;
        if (stagger) CHECK(!step(&m,stagger==1?KEY_A1:KEY_A2));
        CHECK(!step(&m,KEY_ASSIST)); CHECK(!step(&m,0));
    }
    for (int blocked=0;blocked<=1;blocked++) {
        m=fresh(); single(&m,D|F|KEY_HP); to(&m,7);
        step(&m,U);
        contact(&m,blocked?DH_BLOCK:DH_HIT);
        CHECK(step(&m,U)==(blocked?DANTE_NONE:DANTE_SUPER_JUMP));
        CHECK(m.result.launch_jump==!blocked);
    }
    m=fresh(); m.port.air=true; m.port.throwable=true;
    single(&m,B|KEY_HK); to(&m,3); contact(&m,DH_HIT);
    CHECK(!single(&m,KEY_HP));
    to(&m,14); CHECK(m.result.pose.cues&DC_RELEASE);
    CHECK(single(&m,KEY_HP)==DANTE_RAIN_STORM);
    m=fresh(); m.port.air=true;
    dante_enter(&m.state,DANTE_TAG_HIT,0);
    to(&m,4); m.port.air=false; step(&m,0);
    CHECK(contact(&m,DH_HIT).pose.reaction==DR_TAG);
    m=fresh(); m.port.stopped=true; quarter(&m,F,KEY_PUNCH);
    m.port.bars=0; m.port.stopped=false;
    CHECK(!step(&m,0) && !m.spent && !m.state.action);
    m=fresh(); quarter(&m,B,KEY_KICK);
    m.port.paused=true; wait_ticks(&m,8);
    CHECK(m.state.trigger==DANTE_TRIGGER_TICKS);
    m.port.paused=false; m.port.interrupt=DI_HIT; wait_ticks(&m,8);
    CHECK(m.state.trigger==DANTE_TRIGGER_TICKS-8);
    m=fresh(); single(&m,KEY_HP); to(&m,8); single(&m,KEY_HP); to(&m,4);
    CHECK(single(&m,D|KEY_HP)==DANTE_PROP_SHREDDER);
    for (int n=0;n<4;n++) {
        to(&m,6+4*n);
        CHECK(contact(&m,DH_HIT).pose.reaction==(n==3?DR_LAUNCH:DR_HIT));
        CHECK(step(&m,U)==(n==3?DANTE_SUPER_JUMP:DANTE_NONE));
    }
    m=fresh(); single(&m,D|KEY_HP); to(&m,8); contact(&m,DH_HIT);
    m.port.stopped=true;
    CHECK(!step(&m,U));
    m.port.stopped=false;
    CHECK(step(&m,0)==DANTE_SUPER_JUMP && m.result.launch_jump);
}

static void twirl(void) {
    const unsigned period=DANTE_TWIRL_END-DANTE_TWIRL_BEGIN;
    CHECK(period==20 && dante_end(dante_move(DANTE_TAUNT))==58);
    for(unsigned mapped=0;mapped<2;mapped++) {
        const unsigned key=KEY_START|(mapped?0:KEY_LK);
        for(unsigned edge=2;edge<58;edge++) {
            Match m=fresh();
            m.port.mapped_taunt=mapped;
            CHECK(step(&m,key)==DANTE_TAUNT);
            uint32_t serial=m.result.serial;
            bool repeat=edge<DANTE_TWIRL_END;
            unsigned end=58+(repeat?period:0);
            for(unsigned i=1;i<end;i++) {
                CHECK(!step(&m,i==edge?key:0));
                CHECK(m.result.active==DANTE_TAUNT && m.result.serial==serial);
                CHECK(m.result.clock==i-(repeat && i>=DANTE_TWIRL_END?period:0));
                CHECK(!m.spent && !m.result.pose.strike && !m.result.pose.cues);
            }
            CHECK(!step(&m,0) && !m.result.active && !m.state.repeat_twirl);
        }
    }
    Match m=fresh();
    unsigned key=KEY_START|KEY_LK;
    CHECK(step(&m,key)==DANTE_TAUNT);
    for(int i=0;i<58;i++) CHECK(!step(&m,key));
    CHECK(!m.result.active);
    for(unsigned bad=0;bad<4;bad++) {
        m=fresh(); step(&m,key); step(&m,0);
        m.port.stopped=bad==2; m.port.paused=bad==3;
        step(&m,bad==0?KEY_START:bad==1?key|KEY_HP:key);
        CHECK(!m.state.repeat_twirl);
    }
    for(unsigned reset=DI_HIT;reset<=DI_TECHED;reset++) {
        m=fresh(); step(&m,key);step(&m,0);step(&m,key);
        CHECK(m.state.repeat_twirl);
        m.port.interrupt=(DanteInterrupt)reset;step(&m,0);
        CHECK(!m.result.active && !m.state.repeat_twirl);
        m.port.interrupt=DI_NONE;
        step(&m,key);wait_ticks(&m,58);CHECK(!m.result.active);
    }
    m=fresh();step(&m,key);
    /* Several taps in the first turn queue just one. A saved latch survives hit stop. */
    wait_ticks(&m,4);step(&m,key);step(&m,0);step(&m,key);to(&m,35);
    m.port.stopped=true;wait_ticks(&m,7);CHECK(m.result.clock==35 && m.state.repeat_twirl);
    m.port.stopped=false;
    Match copy=m;
    for(unsigned n=0;n<78;n++) {
        step(&m,0);step(&copy,0);
        CHECK(m.result.clock==copy.result.clock && m.result.active==copy.result.active);
        if(!n) CHECK(m.result.clock==16 && !m.state.repeat_twirl);
        if(n==42) CHECK(!m.result.active);
    }
}

static void weapon_geometry(void) {
    for (unsigned taps=0;taps<=8;taps++) {
        int boosted=0;
        for (unsigned t=0;t<119;t++) {
            bool on=dante_boosted_shot(t,taps);
            if (on) CHECK(t>=75 && t<93 && dante_pose(DANTE_MILLION_DOLLARS,t,true).strike>0);
            boosted+=on;
        }
        CHECK(boosted==2*(int)(taps>6?6:taps));
    }
    DantePose rain=dante_pose(DANTE_RAIN_STORM,5,true);
    CHECK(rain.attack.bottom<0 && rain.attack.top<=18);
    CHECK(dante_pose(DANTE_ACID_RAIN,12,true).attack.top>150);
    CHECK(dante_pose(DANTE_CLAY_PIGEON,8,true).attack.top>=120);
    CHECK(dante_pose(DANTE_COLD_SHOWER,5,true).attack.bottom==0);
    CHECK(dante_pose(DANTE_THUNDER_BOLT,7,false).attack.left==-184);
    for(int i=0;i<3;i++) {
        DantePose shot=dante_pose(DANTE_MULTI_LOCK_RELEASE,4+i,true);
        DantePose rocket=dante_pose(DANTE_HYSTERIC,12+i,false);
        CHECK(shot.attack.right==-rocket.attack.left);
        CHECK(shot.attack.left==34+i*80);
    }
}

int main(void) {
    weapon_geometry();
    plans(); human_inputs(); chains(); team_and_contact_fixtures(); interrupts();
    transitions(); corners(); branch_windows(); twirl();
    printf("Dante runtime passed %u checks, %u input ticks, %u pose frames, %u impact probes.\n",
           checks,ticks,frames,receipts);
}
