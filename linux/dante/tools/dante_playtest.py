"""Create a local overlay, without writing to the Integration checkout.

Bind each emitted path over its original read-only during the private build.
Mount the accompanying ports/port directory as /dante. Never include the
private overlay directory or the pack in a public commit.
"""

from pathlib import Path
import argparse
import struct
import zlib


def write_overlay(base, destination, pack):
    if base.resolve() in destination.resolve().parents:
        raise ValueError("choose a destination outside Integration")
    if len(pack) < 64:
        raise ValueError("missing Dante DAT")
    offset = struct.unpack_from("<I", pack, 20)[0]

    def u(i):
        return struct.unpack_from("<I", pack, offset + i)[0]

    for group, action, length in [(7, 71, 100), (7, 64, 119), (26, 7, 58)]:
        first = u(u(256 + group * 4) + action * 4)
        for k in range(length):
            if pack[offset + first + 20 * k + 2 : offset + first + 20 * k + 4] != bytes(
                [1, 128 if k + 1 == length else 0]
            ):
                raise ValueError("wrong animation revision")
    destination.mkdir(parents=True, exist_ok=False)
    src = "src/dc/guest_dv.c"
    s = (base / src).read_text()

    def sub(a, b):
        nonlocal s
        if s.count(a) != 1:
            raise ValueError("guest command hooks have changed")
        s = s.replace(a, b)

    sub(
        "static void strike(P *p)",
        '#include "dante_playtest.inc"\n\nstatic void strike(P *p)',
    )
    sub(
        "    if (p->vital_new <= 0 || p->team_no",
        "    if (p->pl_type == G_DANTE) da_tick(p);\n    if (p->vital_new <= 0 || p->team_no",
    )
    sub("action = dante_command(&in);", "action = da_read(p, &in);")
    sub(
        "    p->tlocal[ACTION] = action;",
        "    if (p->pl_type == G_DANTE) da_begin(p, action);\n    p->tlocal[ACTION] = action;",
    )
    sub(
        "    if (!action || *p->gauge_level < cost || p->act_st == N_SUPER) return 0;",
        """    if (p->pl_type == G_DANTE && p->tlocal[DA_LINK] < 0) {
        p->pl_now_lvbt &= ~KEY_ATCK;
        p->pl_stop_now &= ~KEY_ATCK;
        p->tlocal[EDGE] = p->tlocal[COUNT] = 0;
        return 1;
    }
    if (!action || *p->gauge_level < cost || p->act_st == N_SUPER) return 0;""",
    )
    sub(
        "    if (cost ? !sp_ok_hyper_ck(p) : (p->act_st == N_SPECIAL || !sp_ok_ck(p))) return 0;",
        """    if (!(p->pl_type == G_DANTE && da_can_link(p)) &&
        (cost ? !sp_ok_hyper_ck(p) : (p->act_st == N_SPECIAL || !sp_ok_ck(p)))) return 0;""",
    )
    sub(
        "((dante && action == DANTE_AIR_TRICK) || (!dante && action == VERGIL_TRICK))",
        "(!dante && action == VERGIL_TRICK)",
    )
    sub(
        "((dante && action == DANTE_KILLER_BEE) ||\n            (!dante && (action == VERGIL_HELMET_BREAKER || action == VERGIL_STARFALL)))",
        "(!dante && (action == VERGIL_HELMET_BREAKER || action == VERGIL_STARFALL))",
    )
    sub(
        "p->tlocal[TRIGGER] = 360;",
        "p->tlocal[TRIGGER] = p->pl_type == G_DANTE ? 600 : 360;",
    )
    sub(
        "        motion(p, action, n);",
        """        if (p->pl_type == G_DANTE && da_motion(p,action,n)) {
            strike(p);
            return 1;
        }
        motion(p, action, n);""",
    )

    def output(file, data):
        d = destination / file
        d.parent.mkdir(exist_ok=True, parents=True)
        d.write_text(data)

    output(src, s.replace('"dante_playtest.inc"', '"/dante/game/dante_playtest.inc"'))
    output(
        "src/dc/guest_dante_controls.h", '#include "/dante/include/dante_controls.h"\n'
    )
    output(
        "src/dc/guest_dante_controls.c",
        '#include "/dante/game/dante_controls.c"\n#include "/dante/game/dante_moves.c"\n',
    )
    cm = "ports/CMakeLists.txt"
    cmake = (base / cm).read_text()
    output(
        cm,
        cmake
        + "\nset_property(SOURCE ${GAME}/src/dc/guest_dv.c ${GAME}/src/dc/guest_dante_controls.c APPEND PROPERTY COMPILE_OPTIONS -idirafter/dante/include)\n",
    )
    for f, needle, replacement in [
        (
            "ports/port/game/training_boxes.c",
            "if ((unsigned)p->tlocal[10] <= 360)",
            "if ((unsigned)p->tlocal[10] <= (id == G_DANTE ? 600u : 360u))",
        ),
        (
            "ports/port/sdl/guest_dv_fx.inc",
            "    if(dante){",
            '    if(dante){\n#include "dante_fx.inc"',
        ),
    ]:
        raw = (base / f).read_text()
        if raw.count(needle) != 1:
            raise ValueError(f)
        code = raw.replace(needle, replacement)
        output(f, code.replace('"dante_fx.inc"', '"/dante/sdl/dante_fx.inc"'))
    f = "src/pl_dmg.c"
    raw = (base / f).read_text()
    code = raw.replace(
        '#include "training_damage.h"',
        """#include "training_damage.h"
extern int dv_dante_trigger(const PLAYER_WORK *);
extern Float dv_dante_power(const PLAYER_WORK *,Float);""",
    )
    code = code.replace(
        "\t/* Apply the mask modifiers once",
        "\tf = dv_dante_power(at_w, f) ;\n\t/* Apply the mask modifiers once",
    )
    code = code.replace(
        "static void gauge_add( PLAYER_WORK *pl_w, Sint16 no )\n{\n\tSint16 g ;",
        """static void gauge_add( PLAYER_WORK *pl_w, Sint16 no )
{
	Sint16 g ;
#if defined(HOST_PORT) && defined(TARGET_DC)
	if( no > 0 && dv_dante_trigger(pl_w) ) return ;
#endif""",
    )
    if code.count("dv_dante_") != 4:
        raise ValueError(f)
    output(f, code)
    f = "ports/port/sdl/guest_images.inc"
    raw = (base / f).read_text()
    key = "[G_DANTE] = {254244, 0xab1952e9u}"
    if raw.count(key) != 1:
        raise ValueError(f)
    output(
        f, raw.replace(key, f"[G_DANTE] = {{{len(pack)}, 0x{zlib.crc32(pack):08x}u}}")
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("integration", type=Path)
    ap.add_argument("pack", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    write_overlay(args.integration, args.out, args.pack.read_bytes())
