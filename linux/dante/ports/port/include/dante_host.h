#ifndef DANTE_HOST_H
#define DANTE_HOST_H
#include "dante_runtime.h"
struct PLAYER_WORK;

/* The laboratory produces requests for inspection. It cannot write damage,
   debit a gauge, install a callback table or open a selection cell. */
typedef struct {
    DanteRuntime runtime;
    DanteResult result, impact;
    DanteAction event;
    uint8_t last_hit, grabbed_work;
    bool delay;
} DantePort;
void dante_host_tick(DantePort *port, struct PLAYER_WORK *actor,
                     struct PLAYER_WORK *commands);
void dante_host_observe(struct PLAYER_WORK *actor);
void dante_host_arrive(struct PLAYER_WORK *actor, DanteAction event);
const DantePort *dante_host_work(unsigned work);
void dante_host_reset(unsigned work);
#endif
