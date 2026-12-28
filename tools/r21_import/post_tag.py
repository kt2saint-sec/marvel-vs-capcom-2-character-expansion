"""Replay post-tag 236LP and 236PP in the Linux i386 Ultimate Versus game.

Run with Python 3 in the native test environment. --game is the folder with
umvc2 and libSDL3.so.0. --data and --packs point at the private test inputs.
--geese-sweep checks an early cancel vs Terry and a later OTG vs Cable.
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
    "kyo": (62, 6, 11, (3, 14, 30), (6, 14, 90)),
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
    "terry": (7, 48), "kyo": (5, 53), "iori": (8, 47), "rock": (8, 48),
    "geese": (9, 53), "joe": (9, 47), "haohmaru": (10, 39),
    "rugal": (9, 50), "zero": (14, 40),
}

# Absolute tick, attack row, reaction, HP loss. Joe's fixed-distance
# projectiles give a different contact count at the wall and mid-screen.
CYCLONE_ROWS = (96,) + (105,) * 4 + (106,) * 10
CYCLONE_LOSS = (8, 6, 6, 5, 5, 4, 4, 3, 2, 2, 1, 1, 1, 1, 1)


def cyclone_hits(ticks):
    return tuple((t, CYCLONE_ROWS[i], 1, CYCLONE_LOSS[i]) for i, t in enumerate(ticks))


HITS = {
    "kyo": ((557, 120, 0, 7), (563, 121, 0, 7), (571, 120, 0, 7), (579, 121, 0, 6),
            (587, 120, 0, 6), (594, 121, 0, 6), (602, 120, 0, 6), (610, 122, 1, 8)),
    # All five pulses now form one string. Native combo scaling reduces the last two.
    "rock": ((550, 80, 0, 10), (567, 80, 0, 10), (585, 80, 0, 10),
             (602, 80, 0, 9), (620, 80, 0, 9)),
    "joe": cyclone_hits((553, 573, 582, 590, 599, 608, 617, 626, 634, 643, 652, 661)),
}
POINT_HITS = cyclone_hits((183, 203, 212, 221, 230, 238, 247, 256, 265, 274, 282, 291, 300, 309, 318))
PHASES = {"kyo": {635: (6, 14, 91)}, "rock": {550: (6, 18, 53), 635: (6, 18, 56)}}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def joe_layers(folder, frame, symbols, owner):
    """Inspect the shot chain, where the collision body has no sprite of its own."""
    from linux_ultimate import read_region

    pool = read_region(folder, frame, symbols["Global_work"])
    head = read_region(folder, frame, symbols["Work_chain_top"])
    ptr = struct.unpack_from("<I", head, 4)[0]
    seen, layers = set(), {}
    while ptr:
        offset = ptr - symbols["Global_work"][0]
        require(ptr not in seen and 0 <= offset <= len(pool) - 0x1d0, "invalid shot list")
        seen.add(ptr)
        obj = pool[offset:offset + 0x1d0]
        ptr = struct.unpack_from("<I", obj, 12)[0]
        if obj[1] != CASES["joe"][0] or obj[0x1a4] != owner or obj[0x159] != 15:
            continue
        seq = obj[0x158]
        if seq not in (16, 17, 71):
            continue
        sprite = struct.unpack_from("<i", obj, 0x144)[0]
        require(seq not in layers and obj[0x12c] and sprite != -1 and
                not (obj[0x19c] or obj[0x19d] or obj[0x1a1]), "bad Joe visual layer")
        layers[seq] = sprite & 0x7fff
    return sorted(layers.items())


def replay(name, args, symbols, build, guard_from=None, sweep=None):
    from linux_selection import run, VERSUS
    from linux_ultimate import CVS2_GRID, controls, read_region, read_works

    slot = CASES[name][0]
    grid = [list(row) + [-1] for row in CVS2_GRID]
    for n, y, *_ in CASES.values():
        grid[y][7 if n < 67 else -1] = n
    p1 = (60 if slot == 71 else 71, slot, 60 if slot == 70 else 70)
    p2 = (0, 6, 22)
    if args.joe_point:
        p1, p2 = (68, 69, 70), (23, 22, 11)
    if sweep:
        p1, p2 = (67, 71, 70), (sweep[0], 22, 19)
    teams = tuple(tuple((fighter, 0) for fighter in ids) for ids in (p1, p2))
    select, last = controls(VERSUS, teams, grid)
    start = last + 1460
    inputs = [select]

    def press(t, *buttons):
        inputs.extend(f"{start + t}:{b}" for b in buttons)

    if sweep:
        for t in range(0, 76, 5):
            press(t, "right")
        press(97, "down")
        press(100, "down", "b5")
        end = sweep[1]
        press(end - 10, "down")
        press(end - 5, "down", "right")
        press(end, "right", "b1", "b2")
    elif args.joe_point:
        for t in range(10, 105, 5):
            press(t, "right")
        press(130, "down")
        press(135, "down", "right")
        press(140, "right", "b1", "b2")
    else:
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
    hits = POINT_HITS if args.joe_point else HITS.get(name, ())
    if args.joe_point:
        ticks = [139, 140, 484]
    if guard_from is not None:
        ticks = [309, 310, *range(352, 520), 650]
    else:
        ticks = sorted({*ticks, *PHASES.get(name, {}), *(n for t, *_ in hits for n in (t-1, t))})
    roster = [n for pair in zip(p1, p2) for n in pair]
    if sweep:
        ticks = [*range(99, 250), 354]
    elif name == "geese":
        ticks = sorted(set(ticks) | {180, *range(510, 561)})
    wind_ticks = set()
    if name == "joe" and guard_from is None:
        wind_ticks = {t for t, *_ in hits} | {ticks[-1]}
        if not args.joe_point:
            wind_ticks.add(318)
            ticks = sorted(set(ticks) | wind_ticks)
    with tempfile.TemporaryDirectory(dir=args.scratch) as tmp:
        folder = Path(tmp) / name
        run(args.game, folder, args.data, None, inputs, start + ticks[-1] + 4,
            [start + t for t in ticks], 350, True, options)
        require(digest(folder / "umvc2") == build, "binary changed during suite")
        rows = {}
        for t in ticks:
            units = read_works(folder, start + t, symbols)
            require([w[1] for w in units] == roster,
                    f"wrong roster at tick {t}")
            p, e = units[0 if args.joe_point or sweep else 2], units[1]
            vs = read_region(folder, start + t, symbols["vs_sys_work"])
            rows[t] = dict(active=p[0] and not p[0x411], action=p[0x1d0],
                           animation=(p[0x1e9], p[0x159], p[0x158]),
                           hp=struct.unpack_from("<h", e, 0x420)[0],
                           enemy=e[0x1d0], bars=vs[0x5a])
            if name == "geese":
                rows[t].update(frozen=bool(vs[6]), height=struct.unpack_from("<f", e, 0x38)[0],
                               reaction=e[0x233], received=e[0x1a2])
            if sweep:
                rows[t].update(stance=e[0x1f9], combo=struct.unpack_from("<h", p, 0x260)[0])
            if hits:
                rows[t].update(received=e[0x1a2], reaction=e[0x233],
                               partial=struct.unpack_from("<h", vs, 0x56)[0])
            if guard_from is not None:
                rows[t]["pad"] = struct.unpack_from("<H", e, 0x34a)[0]
            if t in wind_ticks:
                rows[t]["layers"] = joe_layers(folder, start + t, symbols, p[0x1a4])
    if sweep:
        return check_sweep(rows, *sweep)
    if args.joe_point:
        return check_point(rows)
    if guard_from is not None:
        return check_hurricane(guard_from, rows)
    return check(name, rows)


def check_hits(name, rows, expected, before, after):
    for t, attack, reaction, loss in expected:
        r = rows[t]
        require(rows[t-1]["hp"] - r["hp"] == loss and r["received"] == attack and
                r["reaction"] == reaction and r["enemy"] == 32,
                f"{name} expected attack {attack}, reaction {reaction}, loss {loss} at {t}, got {r}")
    require(rows[before]["partial"] == rows[after]["partial"], f"{name} meter refund")
    if name == "joe":
        for t, attack, *_ in expected:
            check_wind(rows[t]["layers"], attack == 96, t)
        require(not rows[after]["layers"], "Joe wind effects survived recovery")


def check_wind(layers, small, tick):
    bounds = {16: (18, 25), 17: (26, 32)} if small else {71: (58, 65)}
    require([seq for seq, _ in layers] == list(bounds) and
            all(bounds[n][0] <= sprite <= bounds[n][1] for n, sprite in layers),
            f"missing or incorrect Joe wind layer at {tick}: {layers}")


def check_point(rows):
    start, end = rows[140], rows[484]
    require(start["active"] and start["action"] == 29 and start["animation"] == CASES["joe"][4],
            "expected Double Cyclone on point")
    require(rows[139]["hp"] == 144 and end["hp"] == 94 and
            rows[139]["bars"] == 3 and end["bars"] == 2, "point Cyclone damage or meter")
    require(end["active"] and not end["action"] and not end["enemy"], "point Cyclone recovery")
    check_hits("joe", rows, POINT_HITS, 139, 484)
    return dict(point=True, contacts=[hit[0] for hit in POINT_HITS], damage=50, verified_ticks=rows)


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


def check_sweep(rows, opponent, command):
    hits = [t for t in range(100, 250) if rows[t]["hp"] < rows[t-1]["hp"]]
    require(rows[command]["animation"] == CASES["geese"][4], "Storm did not cancel sweep")
    require([rows[t]["received"] for t in hits] == [12] + [66] * 5 and
            [rows[t]["combo"] for t in hits] == list(range(1, 7)), f"broken sweep combo {hits}")
    pickup = rows[hits[1]-1]
    # The guest may touch down and get hit within one rendered frame.
    impact = rows[hits[1]]
    require(abs(pickup["height"]) < 0.001 and impact["height"] == 0 and
            impact["reaction"] == 0 and (opponent != 23 or pickup["stance"] == 3),
            "missing ground pickup")
    end = rows[354]
    require(rows[99]["hp"] - end["hp"] == {60: 66, 23: 65}[opponent] and rows[99]["bars"] == 3 and end["bars"] == 2,
            "unexpected sweep damage or cost")
    require(end["active"] and not end["action"] and not end["enemy"], "failed sweep recovery")
    return dict(opponent=opponent, command=command, contacts=hits, verified_ticks=rows)


def check_geese(rows, tag):
    # Ordinary jumping HK deals the same 13 damage and leaves Ryu grounded.
    require(rows[tag]["reaction"] == 10 and rows[180]["height"] > 0,
            "Geese tag did not launch")
    flash = [t for t in range(510, 561) if rows[t]["frozen"]]
    require(flash and flash[0] <= 513, "late or missing Storm flash")
    hits = [t for t in range(510, 561) if rows[t]["hp"] < rows[t-1]["hp"]]
    require(hits and 1 <= hits[0] - flash[-1] <= 2 and rows[hits[0]]["received"] == 66,
            "Geese Storm startup after flash")


def check(name, rows):
    _, _, tag, special, hyper = CASES[name]
    tag_hits = [t for t in range(141, 156) if rows[t]["hp"] < rows[t-1]["hp"]]
    require(len(tag_hits) == 1 and rows[119]["hp"] - rows[225]["hp"] == tag,
            f"unexpected tag contact {tag_hits}")
    if name == "geese":
        check_geese(rows, tag_hits[0])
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
    if name in HITS:
        check_hits(name, rows, HITS[name], 509, 929)
    if name == "joe":
        check_wind(rows[318]["layers"], True, 318)
    for t, animation in PHASES.get(name, {}).items():
        require(rows[t]["animation"] == animation and rows[t]["action"] == 29,
                f"{name} missing super phase {animation} at {t}")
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
    mode.add_argument("--joe-point", action="store_true",
                      help="Check Joe's mid-screen Double Cyclone against Cable")
    mode.add_argument("--geese-sweep", action="store_true",
                      help="Check 2HK into 236PP against Terry and Cable")
    args = parser.parse_args()
    from linux_selection import game_symbols

    symbols = game_symbols(args.game / "umvc2", "vs_sys_work", "Global_work", "Work_chain_top")
    build = digest(args.game / "umvc2")
    failures = []
    with args.output.open("x") as out:
        cases = ([("joe", 240), ("joe", 357)] if args.joe_hurricane else
                 [(name, None) for name in (["joe"] if args.joe_point else args.fighter or CASES)])
        if args.geese_sweep:
            cases = [("geese", (60, 115)), ("geese", (23, 140))]
        for name, variant in cases:
            guard_from, sweep = (None, variant) if args.geese_sweep else (variant, None)
            result = dict(fighter=name, build=build)
            try:
                result.update(replay(name, args, symbols, build, guard_from, sweep))
                if sweep:
                    print(name, "sweep vs", sweep[0], result["contacts"], flush=True)
                elif args.joe_point:
                    print(name, "on point", len(result["contacts"]), result["damage"], flush=True)
                elif guard_from is None:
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
