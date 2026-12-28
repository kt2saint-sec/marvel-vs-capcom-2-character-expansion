#ifndef MVC2_R21_TAG_H
#define MVC2_R21_TAG_H
#include "r21_routes.h"

/* Own only the tag's animation and attack. The team controller still owns
 * entry velocity, movement, collision, landing and bench transitions. */
enum R21TagStep { R21_ENTER, R21_FLY, R21_LAND, R21_RECOVER };
static inline int r21_tag_frame(const R21Fighter *f, PLAYER_WORK *p, enum R21TagStep step)
{
    if (!f || !p || p->pl_type != f->host || !p->char_adrs || !p->frame_box_tbl)
        return R21_INVALID;
    if (step == R21_ENTER) {
        pl_char_set(p, f->tag.group, f->tag.sequence);
        HIT_RESET(p);
    } else {
        if (r21_tag_attack(f, p) == R21_INVALID) return R21_INVALID;
        if (step == R21_LAND) {
            pl_char_set2(p, f->tag.group, f->tag.sequence, f->tag.recovery);
        } else if (step == R21_RECOVER) {
            if (p->cg_end_flag & CG_END) return 0;
            if (pl_char_move(p) < 0) return R21_INVALID;
        } else if (step == R21_FLY) {
            /* Hold exactly the last active cell until the host reports landing. */
            if (p->cg_end_flag & CG_END) return R21_INVALID;
            const void *last = p->char_adrs + f->tag.start +
                               (f->tag.recovery - 1) * sizeof(CHAR_DATA);
            if ((p->cg_ctr != 1 || (const void *)p->cg_adrs != last) &&
                pl_char_move(p) < 0) return R21_INVALID;
        } else return R21_INVALID;
    }
    int hit = r21_tag_attack(f, p);
    if (hit == R21_INVALID || (step >= R21_LAND && hit)) return R21_INVALID;
    p->atck_no = hit;
    return 1;
}
#endif
