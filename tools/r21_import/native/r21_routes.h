#ifndef MVC2_R21_ROUTES_H
#define MVC2_R21_ROUTES_H

#include "player.h"
#include "pl_char.h"
#include "guest_ids.h"

/* Cache offsets refer to the source work or private bank. Never cast a DC
 * offset into a host PLAYER_WORK. A consuming actor owns its COM_WORKs. */
typedef enum { R21_ACTOR, R21_PRIVATE, R21_HYPER } R21Bank;
enum { R21_NONE = 255, R21_INVALID = -1 };

typedef struct {
    const char *name;
    Uint8 fighter, selector, bars;
    R21Bank bank;
    Uint16 offset;
    struct { Uint8 group, first, strong; } start;
    Uint16 words[8];
} R21Command;

typedef struct {
    const char *name;
    Uint8 host, disc;
    Uint32 bytes, crc32;
    const R21Command *commands;
    unsigned count;
    struct { Uint8 group, sequence, frame_attack, attack, reaction, damage, recovery; Uint32 start; } tag;
    struct { Uint8 group, sequence, attack; } snap;
    struct { Uint16 reach; Uint8 group, sequence[3], first_hit; } grab;
    struct { Uint8 selector, strength, group, sequence, partial; } assists[3];
} R21Fighter;

/* Bind only to a preflighted image. Caller supplies its measured identity. */
static inline int r21_matches(const R21Fighter *f, unsigned host, unsigned disc,
                              unsigned bytes, unsigned crc32)
{
    return f && f->host == host && f->disc == disc && f->bytes == bytes && f->crc32 == crc32;
}

/* Poll once per input visit, before checking the meter. Return 1 only for
 * recognition. Context, private classifier, priority and debit are separate.
 * Never let the parser's donor CPU number activate a player route. */
static inline int r21_poll(const R21Fighter *f, unsigned i, PLAYER_WORK *p, COM_WORK *history)
{
    if (!f || !p || !history || p->cpu_flag || p->pl_type != f->host || i >= f->count ||
        f->commands[i].fighter != f->host) return R21_INVALID;
    Uint16 words[8];
    for (int j = 0; j < 8; ++j) words[j] = f->commands[i].words[j];
    return com_nml_ck(p, words, history);
}

/* Apply the tag hit override only on its own active frame. Zero on startup
 * and recovery. No guessing if the callback selected another sequence. */
static inline int r21_tag_attack(const R21Fighter *f, const PLAYER_WORK *p)
{
    if (!f || !p || p->pl_type != f->host || p->char_no.b.grp != f->tag.group ||
        p->char_no.b.no != f->tag.sequence || !p->frame_box) return R21_INVALID;
    if (!p->cg_prm) return 0;
    if ((Uint8)p->cg_prm != f->tag.frame_attack) return R21_INVALID;
    return (p->frame_box->atck_box || p->frame_box->atck_box2 > 0) ? f->tag.attack : 0;
}
#endif
