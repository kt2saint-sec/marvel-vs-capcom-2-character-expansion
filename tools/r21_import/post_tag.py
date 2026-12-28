"""Replay post-tag 236LP and 236PP in the Linux i386 Ultimate Versus game.

Run with Python 3 in the native test environment. --game is the folder with
umvc2 and libSDL3.so.0. --data and --packs point at the private test inputs.
Only numeric results leave the temporary match directory.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ports/tests/scenarios"))

# Slot, position in the unlocked roster, tag damage and the independently
# expected (selector, group, animation) on each command's first frame.
CASES = {
    "terry": (60, 1, 12, (0, 14, 2), (5, 14, 23)),
    "kyo": (62, 6, 11, (3, 14, 30), (6, 14, 60)),
    "iori": (64, 0, 12, (0, 14, 2), (5, 17, 39)),
    "rock": (66, 7, 12, (0, 14, 0), (6, 18, 50)),
    "geese": (67, 1, 13, (0, 15, 0), (3, 22, 14)),
    "joe": (68, 2, 14, (1, 14, 0), (3, 14, 16)),
    "haohmaru": (69, 3, 11, (30, 14, 3), (33, 14, 23)),
    "rugal": (70, 4, 15, (32, 14, 0), (39, 14, 34)),
    "zero": (71, 5, 5, (60, 15, 0), (40, 12, 0)),
}


# Measured against idle Ryu after the matching tag damage. Check the whole
# attack so a missing late hit cannot pass by merely starting the move.
DAMAGE = {
    "terry": (7, 48), "kyo": (5, 49), "iori": (8, 47), "rock": (8, 40),
    "geese": (9, 53), "joe": (9, 60), "haohmaru": (10, 39),
    "rugal": (9, 50), "zero": (14, 40),
}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(name, args, symbols, build, guard_from=None):
    from linux_selection import run, VERSUS
    from linux_ultimate import CVS2_GRID, controls, read_region, read_works

    slot = CASES[name][0]
    grid = [list(row) + [-1] for row in CVS2_GRID]
    for n, y, *_ in CASES.values():
        grid[y][7 if n < 67 else -1] = n
    p1 = (60 if slot == 71 else 71, slot, 60 if slot == 70 else 70)
    teams = tuple(tuple((fighter, 0) for fighter in ids) for ids in (p1, (0, 6, 22)))
    select, last = controls(VERSUS, teams, grid)
    start = last + 1460
    inputs = [select]

    def press(t, *buttons):
        inputs.extend(f"{start + t}:{b}" for b in buttons)

    for t in range(0, 120, 5):
        press(t, "right")
    press(120, "b1", "b4")
    for walk, end in ((250, 310), (430, 510)):
        for t in range(walk, end - 15, 5):
            press(t, "right")
        press(end - 10, "down")
        press(end - 5, "down", "right")
        press(end, "right", "b1")
        if guard_from is not None:
            press(end, "b5")
            for t in range(guard_from, 585, 5):
                press(t, "p2right")
            break
        if end == 510:
            press(end, "b2")
    # Only the initial team meters are set. Every action uses pad events.
    options = dict(MVC2_RDTHREADS="1", MVC2_UNLOCK="1", MVC2_STAGE="102",
                   MVC2_STATE_RAM="0c000000-0c000010", MVC2_EXPANSION_DIR=str(args.packs),
                   MVC2_POKE=f"{symbols['vs_sys_work'][0] + 0x5a:x}:2:771@{start-30}")
    ticks = [0, 119, *range(140, 156), 225, 309, 310, 425, 509, 510, 929]
    if guard_from is not None:
        ticks = [309, 310, *range(352, 520), 650]
    with tempfile.TemporaryDirectory(dir=args.scratch) as tmp:
        folder = Path(tmp) / name
        run(args.game, folder, args.data, None, inputs, start + ticks[-1] + 4,
            [start + t for t in ticks], 350, True, options)
        require(digest(folder / "umvc2") == build, "binary changed during suite")
        rows = {}
        for t in ticks:
            units = read_works(folder, start + t, symbols)
            require([w[1] for w in units] == [p1[0], 0, slot, 6, p1[2], 22],
                    f"wrong roster at tick {t}")
            p, e = units[2], units[1]
            bars = read_region(folder, start + t, symbols["vs_sys_work"])[0x5a]
            rows[t] = dict(active=p[0] and not p[0x411], action=p[0x1d0],
                           animation=(p[0x1e9], p[0x159], p[0x158]),
                           hp=struct.unpack_from("<h", e, 0x420)[0],
                           enemy=e[0x1d0], bars=bars)
            if guard_from is not None:
                rows[t].update(pad=struct.unpack_from("<H", e, 0x34a)[0],
                               received=e[0x1a2], reaction=e[0x233])
    if guard_from is not None:
        return check_hurricane(guard_from, rows)
    return check(name, rows)


def check_hurricane(guard_from, rows):
    require(rows[309]["hp"] == 130 and rows[309]["bars"] == 3 and
            rows[310]["action"] == 29 and rows[310]["animation"] == (4, 14, 39),
            "expected Joe's tag and Hurricane Tiger")
    end = rows[650]
    require(end["active"] and not end["action"] and not end["enemy"] and end["bars"] == 2,
            "Hurricane Tiger recovery or meter")
    contacts = [t for t in range(353, 520) if rows[t]["hp"] < rows[t-1]["hp"]]
    require(all(rows[t]["pad"] & 0x400 for t in contacts if t >= guard_from),
            "missing P2 back input")
    if guard_from == 240:
        require(len(contacts) == 7 and end["hp"] == 123 and
                all(rows[t]["enemy"] == 18 for t in contacts), "opening guard failed")
    else:
        require(len(contacts) == 15 and end["hp"] == 95 and
                all(rows[t]["enemy"] == 32 for t in contacts) and
                [(rows[t]["received"], rows[t]["reaction"]) for t in contacts[-3:]]
                == [(100, 0), (100, 0), (74, 1)], "broken tornado to rising kick link")
    return dict(guard_from=guard_from, contacts=contacts, damage=130-end["hp"], verified_ticks=rows)


def check(name, rows):
    _, _, tag, special, hyper = CASES[name]
    tag_hits = [t for t in range(141, 156) if rows[t]["hp"] < rows[t-1]["hp"]]
    require(len(tag_hits) == 1 and rows[119]["hp"] - rows[225]["hp"] == tag,
            f"unexpected tag contact {tag_hits}")
    # Ryu is still landing from the launch on 225. Require him to be
    # actionable before the first move, after the incoming fighter walks.
    require(rows[225]["active"] and not rows[225]["action"] and not rows[309]["enemy"],
            "incoming fighter or target failed to recover from tag")
    for t in (425, 929):
        r = rows[t]
        require(r["active"] and not r["action"] and not r["enemy"], f"no recovery at {t}: {r}")
    for t, act, expected in ((310, 21, special), (510, 29, hyper)):
        r = rows[t]
        require(r["active"] and r["action"] == act and r["animation"] == expected,
                f"wrong move at {t}: {r}")
    damage = [rows[a]["hp"] - rows[b]["hp"] for a, b in ((309, 425), (509, 929))]
    meter = [rows[t]["bars"] for t in (225, 309, 425, 509, 929)]
    require(tuple(damage) == DAMAGE[name] and meter == [3, 3, 3, 3, 2],
            f"expected {DAMAGE[name]} damage, got {damage}, bars {meter}")
    return dict(tag_tick=tag_hits[0], tag_damage=tag, special_damage=damage[0],
                super_damage=damage[1], meter=meter, verified_ticks=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("game", "data", "packs", "scratch"):
        parser.add_argument("--" + key, required=True, type=lambda p: Path(p).resolve(strict=True))
    parser.add_argument("--output", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fighter", action="append", choices=CASES)
    mode.add_argument("--joe-hurricane", action="store_true",
                      help="Check 236LP+HK with back held before and after the opener")
    args = parser.parse_args()
    from linux_selection import game_symbols

    symbols = game_symbols(args.game / "umvc2", "vs_sys_work")
    build = digest(args.game / "umvc2")
    failures = []
    with args.output.open("x") as out:
        cases = ([("joe", 240), ("joe", 357)] if args.joe_hurricane else
                 [(name, None) for name in args.fighter or CASES])
        for name, guard_from in cases:
            result = dict(fighter=name, build=build)
            try:
                result.update(replay(name, args, symbols, build, guard_from))
                if guard_from is None:
                    print(name, result["tag_damage"], result["special_damage"], result["super_damage"], flush=True)
                else:
                    print(name, "back from", guard_from, "damage", result["damage"], flush=True)
            except Exception as error:
                result["error"] = str(error)
                failures.append(name)
                print(name, str(error)[:240], file=sys.stderr, flush=True)
            print(json.dumps(result), file=out, flush=True)
    if failures:
        sys.exit("Failed: " + ", ".join(failures))


if __name__ == "__main__":
    main()
