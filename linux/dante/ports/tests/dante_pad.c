/* Pull in the original pl_sw_set for a headless pad test. The legacy module
   calls this unrelated function without its prototype in the game build. */
struct PLAYER_WORK;
extern struct PLAYER_WORK *pls15_03_set(struct PLAYER_WORK *);
#include "pl_sub.c"
