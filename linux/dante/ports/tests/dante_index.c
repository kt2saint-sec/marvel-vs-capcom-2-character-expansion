/* CPU-only table probe. No native DAT, ART, renderer or player registration. */
#include "dante_runtime.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

#ifdef NDEBUG
#error "The handoff probe must run with assertions enabled"
#endif

static const struct {
    DanteAction from, into;
    unsigned keys, first, last;
} links[] = {
#define ROUTE(a,b,k,l,h) {DANTE_##a,DANTE_##b,k,l,h}
#include "dante_followups.inc"
#undef ROUTE
};

static void sample_action(DanteAction a) {
    const DanteMove *m=dante_move(a);
    assert(m && m->name && dante_end(m)>0);
    printf("%s{\"id\":%d,\"name\":\"%s\",\"bars\":%u,\"shape\":%d,"
           "\"startup\":%d,\"active\":%d,\"hits\":%d,\"period\":%d,"
           "\"recovery\":%d,\"damage\":%d,\"stop\":%d,\"end\":%u,\"samples\":[",
           a?",":"",a,m->name,dante_bars(a),m->shape,m->startup,m->active,m->hits,
           m->period,m->recovery,m->damage,m->stop,dante_end(m));
    for(unsigned t=0;t<dante_end(m);t++) {
        DantePose p=dante_pose(a,t,true),q=dante_pose(a,t,false);
        assert(p.attack.left==-q.attack.right && p.attack.right==-q.attack.left &&
               p.attack.top==q.attack.top && p.attack.bottom==q.attack.bottom);
        assert(p.hurt.left==-q.hurt.right && p.hurt.right==-q.hurt.left &&
               p.hurt.top==q.hurt.top && p.hurt.bottom==q.hurt.bottom);
        printf("%s[%d,%d,%d,%d,%d,%d,%d,%u,%u,[%d,%d,%d,%d],[%d,%d,%d,%d]]",
               t?",":"",p.phase,p.strike,p.reaction,p.damage,p.stop,p.effect,p.cues,
               dante_windows(a,t,false),dante_windows(a,t,true),
               p.attack.left,p.attack.bottom,p.attack.right,p.attack.top,
               p.hurt.left,p.hurt.bottom,p.hurt.right,p.hurt.top);
    }
    printf("]}");
}

static unsigned relative(unsigned word) {
    return 5 + !!(word&KEY_FORWARD) - !!(word&KEY_BACK) - 3*!!(word&KEY_DOWN);
}

static void followups(void) {
    for(unsigned i=0;i<sizeof links/sizeof *links;i++) {
        DanteAction a=links[i].from, b=links[i].into;
        unsigned key=links[i].keys;
        DanteInput in={.current=a,.pressed=key&KEY_BUTTON,.held=key,.direction=relative(key),
            .airborne=a==DANTE_AIR_HP || a==DANTE_AIR_THROW_BACK || a==DANTE_AIR_THROW_FORWARD ||
                      a==DANTE_RAIN_STORM || a==DANTE_KILLER_BEE,
            .opponent_down=b==DANTE_WILD_STOMP};
        for(unsigned t=0;t<dante_end(dante_move(a));t++) {
            in.windows=dante_windows(a,t,true);
            bool legal=t>=links[i].first && t<=links[i].last;
            assert(legal==!!(in.windows&DANTE_FOLLOW));
            if (legal) assert(dante_command(&in)==b);
        }
        printf("%s[%d,%d,%d,%d,%d,%u,%u]",i?",":"",a,b,in.airborne,in.direction,
               in.pressed,links[i].first,links[i].last);
    }
}

/* Test contexts the flat importer cannot encode, including releases. */
enum { AIR=1, CLOSE=2, TRIGGER=4, FLYING=8 };
static void context(DanteAction a, DanteAction from, const char *motion,
                    unsigned press, unsigned release, unsigned flags,const char *gate) {
    DanteInput in={.held=press,.pressed=press,.released=release,.charge_button=release,
        .current=from,.bars=5,.available=KEY_ASSIST,.airborne=!!(flags&AIR),
        .devil_trigger=!!(flags&TRIGGER),.flying=!!(flags&FLYING),.throwable=!!(flags&CLOSE)};
    in.count=strlen(motion)-1;
    assert(in.count<=DANTE_BUFFER);
    for(unsigned i=0;i<in.count;i++) in.history[i]=motion[i]-'0';
    in.direction=motion[in.count]-'0';
    unsigned first=0,last=0;
    if(from) {
        unsigned end=dante_end(dante_move(from));
        first=end;
        for(unsigned t=0;t<end;t++) {
            in.windows=dante_windows(from,t,true);
            if(dante_command(&in)!=a) continue;
            if(first==end) first=t;
            else assert(t==last+1);
            last=t;
        }
        assert(first<end);
    } else assert(dante_command(&in)==a);
    printf(",[%d,%d,%d,\"%s\",%u,%u,\"%s\",%u,%u]",a,from,in.airborne,motion,press,release,gate,first,last);
}

static void contexts(void) {
#define FREE(a,m,k,f,g) context(DANTE_##a,DANTE_NONE,m,k,0,f,g)
    FREE(STINGER,"6",KEY_HP,0,"outside_throw");
    for(int i=0;i<2;i++) {
        unsigned heavy=i?KEY_HK:KEY_HP;
        FREE(THROW_FORWARD,"6",heavy,CLOSE,"throwable");
        FREE(THROW_BACK,"4",heavy,CLOSE,"throwable");
        FREE(AIR_THROW_FORWARD,"6",heavy,AIR|CLOSE,"throwable");
        FREE(AIR_THROW_BACK,"4",heavy,AIR|CLOSE,"throwable");
        FREE(VORTEX,"623",i?KEY_HK:KEY_LK,AIR|TRIGGER,"trigger_on");
        FREE(AIR_RAID,"214",KEY_HK,i?AIR|TRIGGER:TRIGGER,"trigger_on_not_flying");
        FREE(END_AIR_RAID,"214",KEY_HK,(i?AIR:0)|TRIGGER|FLYING,"trigger_flying");
        context(DANTE_AIR_PLAY_RELEASE,DANTE_AIR_PLAY,"5",0,i?KEY_HP:KEY_LP,AIR,"owner_release");
    }
    FREE(REVOLVER_HEAVY,"214",KEY_HK,0,"trigger_off");
    FREE(DEVIL_TRIGGER,"214",KEY_KICK,0,"trigger_off");
    FREE(AIR_PLAY,"236",KEY_HP,AIR,"trigger_off");
    FREE(THUNDER_BOLT,"236",KEY_HP,AIR|TRIGGER,"trigger_on");
    FREE(DASH_FORWARD,"656",0,0,"double_tap");
    FREE(DASH_BACK,"454",0,0,"double_tap");
    FREE(AIR_HIKE,"58",0,AIR,"jump_available");
    FREE(BOLD_MOVE,"5",KEY_LP|KEY_HK,0,"neutral_or_bold_cancel");
    FREE(TAUNT,"5",KEY_START|KEY_LK,0,"taunt");
    FREE(ASSIST_1,"5",KEY_A1,0,"eligible_release_within_15");
    FREE(ASSIST_2,"5",KEY_A2,0,"eligible_release_within_15");
    FREE(TAG_1,"5",KEY_LIGHT,0,"same_tick_reserve_ready");
    FREE(TAG_2,"5",KEY_HEAVY,0,"same_tick_reserve_ready");
    FREE(SNAP_1,"236",KEY_A1,0,"snap");
    FREE(SNAP_2,"236",KEY_A2,0,"snap");
    FREE(TEAM_HYPER,"5",KEY_ASSIST,0,"team_ready");
#undef FREE
    context(DANTE_MULTI_LOCK_RELEASE,DANTE_MULTI_LOCK,"5",0,KEY_LP,0,"owner_release");
    context(DANTE_KILLER_BEE,DANTE_RAIN_STORM,"236",KEY_LK,0,AIR,"follow");
    context(DANTE_AIR_HK,DANTE_AIR_HP,"5",KEY_HK,0,AIR,"chain");
    for(unsigned i=0;i<3;i++) {
        DanteAction lp=i==0?DANTE_STAND_LP:i==1?DANTE_LOW_LP:DANTE_AIR_LP;
        DanteAction lk=i==0?DANTE_STAND_LK:i==1?DANTE_LOW_LK:DANTE_AIR_LK;
        for(unsigned j=0;j<(i==1?3u:1u);j++) {
            char m[]={i==1?(char)('1'+j):'5',0};
            context(lp+1,lp,m,KEY_LP,0,i==2?AIR:0,"chain");
            context(lk+1,lk,m,KEY_LK,0,i==2?AIR:0,"chain");
        }
    }
}

int main(void) {
    printf("{\"reserved\":%d,\"command_count\":%d,\"action_count\":%d,\"buffer\":%d,"
           "\"trigger_ticks\":%d,\"moves\":[",DANTE_HOST_ID,DANTE_COMMAND_COUNT,
           DANTE_ACTION_COUNT,DANTE_BUFFER,DANTE_TRIGGER_TICKS);
    for(int a=0;a<DANTE_ACTION_COUNT;a++) sample_action(a);
    printf("],\"followups\":[");
    followups();
    printf("],\"contexts\":[[0,0,0,\"5\",0,0,\"idle\",0,0]");
    contexts();
    printf("],\"assists\":[");
    for(int i=0;i<3;i++) {
        DanteRuntime s={0};
        DanteResult r=dante_enter(&s,DANTE_ASSIST_1,i);
        assert(r.active==dante_assist(i) && !r.spend && s.assist);
        printf("%s%d",i?",":"",r.active);
    }
    puts("]}");
    return ferror(stdout)?1:0;
}
