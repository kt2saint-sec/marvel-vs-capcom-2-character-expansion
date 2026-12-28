#ifndef DANTE_RUNTIME_H
#define DANTE_RUNTIME_H
#include "dante_moves.h"

/* Reservation only. No catalog entry or player data is installed. */
enum { DANTE_HOST_ID = 72, DANTE_TRIGGER_TICKS = 600 };
/* One pistol revolution in the 58-tick taunt. End is exclusive. */
enum { DANTE_TWIRL_BEGIN = 16, DANTE_TWIRL_END = 36 };
typedef enum { DH_NONE, DH_HIT, DH_BLOCK } DanteContact;
typedef enum { DI_NONE, DI_HIT, DI_TAG_OUT, DI_KO, DI_RESET, DI_TECHED } DanteInterrupt;
typedef enum { DD_NONE, DD_GUARD, DD_CAUGHT, DD_RECOVER } DanteDefense;
typedef struct {
    /* Eligibility masks use current reserve order (KEY_A1, KEY_A2).
       Work bits identify physical slots, even after reordering. */
    uint16_t present, alive, ready, assists, targets;
    uint8_t work_bit[3], used_hypers;
    bool forbidden, delay;
} DanteTeam;

typedef struct {
    /* Held, pressed and released are already facing-relative host words. */
    uint16_t held, pressed, released;
    bool right, air, super_jump, stopped, paused, locked;
    bool throwable, opponent_down, push_ok, tech_ok, mapped_taunt;
    uint8_t bars;
    DanteInterrupt interrupt;
    DanteDefense defense;
    DanteTeam team;
} DanteTick;

typedef struct {
    /* No pointers. Rollback snapshots include all directional and paired
       edges, the pending command, charge ownership and impact suppression. */
    uint32_t serial, projectile;
    uint16_t trigger, charge_button, pending_button, previous_edge;
    uint8_t history[DANTE_BUFFER], count, clock, jumps, used, mash;
    uint8_t assist_timer[2], contacted, up_timer;
    DanteDefense defense;
    DanteAction action, pending, buffered;
    uint16_t buffered_button;
    bool seen, air, right, flying, hit, confirmed, launched, captured, grab_right, assist;
    bool repeat_twirl;
} DanteRuntime;

typedef struct {
    DanteAction accepted, active;
    uint32_t serial, destroy;
    uint8_t clock, spend, target, team_bits, extra;
    bool delayed, launch_jump, attached, detach, right;
    DantePose pose;
} DanteResult;

/* Each accepted edge yields at most one request. The port owns actual
   movement, hit resolution and meter debits. Events are not direct writes. */
DanteResult dante_tick(DanteRuntime *s, const DanteTick *t);
void dante_clear_commands(DanteRuntime *s);
DanteResult dante_enter(DanteRuntime *s, DanteAction entry, unsigned assist_choice);
DanteResult dante_impact(DanteRuntime *s, uint32_t serial, unsigned strike,
                         DanteContact contact, uint16_t live_targets);
int dante_constrain(int origin, int displacement, int left, int right);
/* Inputs are stage coordinates with stage edges inset by body radii.
   While attached, lift is the target's height relative to the thrower.
   A nonzero rise requests a warp that high above the opponent. */
typedef struct { int owner, target, lift, rise; } DantePlacement;
DantePlacement dante_place(const DanteResult *event, int owner, int target, int left, int right);
#endif
