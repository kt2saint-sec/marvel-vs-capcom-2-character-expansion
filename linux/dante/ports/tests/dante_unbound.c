/* Emit only context-independent inputs for an idle actor. The importer
   accepts one stance, a relative direction sequence and one button mask. */
#include "dante_runtime.h"
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const unsigned stick[] = {0, KEY_DOWN|KEY_BACK, KEY_DOWN, KEY_DOWN|KEY_FORWARD,
    KEY_BACK, 0, KEY_FORWARD, KEY_UP|KEY_BACK, KEY_UP, KEY_UP|KEY_FORWARD};
static unsigned count;

static void route(bool air,const char *motion,unsigned button,const char *label,DanteAction expected) {
    const DanteMove *move=dante_move(expected);
    unsigned bars=dante_bars(expected);
    for (unsigned mode=0;mode<8;mode++) {
        DanteRuntime state={.trigger=(mode&1)?100:0,.flying=!!(mode&4)};
        if (state.flying && !state.trigger) continue;
        DanteTick t={.air=air,.right=true,.throwable=!!(mode&2),.bars=bars};
        DanteResult result={0};
        for (const char *p=motion;*p;p++) {
            unsigned word=stick[*p-'0']|(p[1]?0:button);
            t.pressed=word&~t.held; t.released=t.held&~word; t.held=word;
            result=dante_tick(&state,&t);
            if (result.accepted && p[1]) abort();
        }
        if (!result.accepted) {
            t.pressed=t.released=0;
            result=dante_tick(&state,&t);
        }
        if (result.accepted!=expected || result.spend!=bars) {
            fprintf(stderr,"ambiguous: %d %s %s (%u) expected %s got %s\n",
                    air,motion,label,mode,move->name,dante_move(result.accepted)->name);
            exit(1);
        }
    }
    if (count++) puts(",");
    printf("    {\"name\": \"");
    for (const char *p=move->name;*p;p++) putchar(tolower((unsigned char)*p));
    printf("\", \"state\": %d, \"stance\": \"%s\", \"motion\": \"%s\", \"buttons\": \"%s\", \"bars\": %u}",
           expected,air?"air":"ground",motion,label,bars);
}

#define G(m,b,a) route(false,m,KEY_##b,#b,DANTE_##a)
#define A(m,b,a) route(true,m,KEY_##b,#b,DANTE_##a)
int main(void) {
    puts("{\n  \"schema\": \"mvc2.controls.v1\",\n  \"fighter\": \"dante\",\n  \"commands\": [");
    G("5",LP,STAND_LP); G("5",LK,STAND_LK); G("5",HP,STAND_HP); G("5",HK,STAND_HK);
    for(char d='1';d<='3';d++) {
        char m[]={d,0};
        G(m,LP,LOW_LP); G(m,LK,LOW_LK); G(m,HP,LAUNCHER); G(m,HK,LOW_HK);
    }
    A("5",LP,AIR_LP); A("5",LK,AIR_LK); A("5",HP,AIR_HP); A("5",HK,AIR_HK);
    G("236",LP,MULTI_LOCK); G("236",LK,CRYSTAL); G("236",HP,HYSTERIC); G("236",HK,DRIVE);
    G("214",LP,REVERB_SHOCK); G("214",HP,JET_STREAM); G("214",LK,REVOLVER_LIGHT);
    G("623",LP,TWISTER); G("623",HP,JAM_SESSION);
    G("623",LK,VOLCANO_LIGHT); G("623",HK,VOLCANO_HEAVY);
    A("236",LP,AIR_PLAY); A("236",LK,KILLER_BEE); A("236",HK,SKY_DANCE);
    G("252",LK,AIR_TRICK); G("252",HK,AIR_TRICK);
    A("252",LK,AIR_TRICK); A("252",HK,AIR_TRICK);
    route(false,"5",KEY_PUNCH,"PP",DANTE_DASH_FORWARD);
    route(false,"4",KEY_PUNCH,"PP",DANTE_DASH_BACK);
    route(false,"5",KEY_KICK,"KK",DANTE_SUPER_JUMP);
    route(false,"236",KEY_PUNCH,"PP",DANTE_MILLION_DOLLARS);
    route(false,"623",KEY_PUNCH,"PP",DANTE_DEVIL_MUST_DIE);
    puts("\n  ]\n}");
    return ferror(stdout)?1:0;
}
