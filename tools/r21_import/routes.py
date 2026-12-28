"""Translate authored R21 command records, keeping interpreter and actor IDs separate.

Use literal tables from the private Python builders, never run their build steps.
The offsets refer only to the pinned R21 release. Check descriptors against every
deployed placement when stored in an overlay. Never scan for 'similar' templates.
"""

import ast
import json
import struct
from dataclasses import asdict, dataclass
from pathlib import Path

from .pack import require, sha

PINS = json.loads(Path(__file__).with_name("scripts.json").read_text())
DIRECTIONS = {0x1000: "2", 0x1800: "3", 0x800: "6", 0x400: "4", 0x1400: "1"}


def original(root, name):
    raw = (root / name).read_bytes()
    require(sha(raw) == PINS[name], "different source revision " + name)
    return raw.decode()


def script(root, name):
    return ast.parse(original(root, "tools/" + name + ".py"))


def literal(tree, name):
    found = [
        n.value
        for n in ast.walk(tree)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)
    ]
    require(len(found) == 1, "ambiguous or missing source table " + name)
    return ast.literal_eval(found[0])


def loop(tree, target, contains=None):
    nodes = [
        n.iter
        for n in ast.walk(tree)
        if isinstance(n, ast.For)
        and ast.unparse(n.target) == target
        and (not contains or contains in ast.unparse(n.iter))
    ]
    require(len(nodes) == 1, "missing source loop " + target)
    return ast.literal_eval(nodes[0])


@dataclass(frozen=True)
class Route:
    name: str
    selector: int | None  # actor ingress, not the donor CPU template
    cache: int
    bank: str
    meter: int
    section: str
    offset: int
    words: tuple
    animation: tuple | None = None

    def record(self):
        return dict(
            asdict(self),
            direction="".join(DIRECTIONS[x] for x in self.words[4:7]),
            source_cpu=self.words[2],
            buttons=self.words[7],
            flags=self.words[1],
        )


def commands(src, key, raw, modules):
    rows = []

    def add(
        name,
        selector,
        cache,
        meter,
        offset,
        expected=None,
        *,
        section="module",
        bank="actor",
        animation=None,
    ):
        locations = {"module": modules, "boot": [src.boot], "dat": [raw]}[section]
        words = struct.unpack_from("<8H", locations[0], offset)
        for data in locations[1:]:
            require(
                struct.unpack_from("<8H", data, offset) == words,
                (key, name, "placement drift"),
            )
        if expected is not None:
            require(
                words == tuple(expected),
                (key, name, "deployed command differs", words, expected),
            )
        require(
            words[0] == 3
            and words[3] == 0
            and all(v in DIRECTIONS for v in words[4:7]),
            (name, "motion"),
        )
        require(
            words[1] in (0, 0x1000, 0x2000, 0x5000, 0x8100, 0x9100)
            and words[7] in (0x60, 0x300, 0x220, 0x360),
            (name, "flags/buttons"),
        )
        require(
            meter in (0, 1, 3) and (not meter or words[1] & 0x8100 == 0x8100),
            (name, "meter"),
        )
        require(not any(r.name == name for r in rows), ("duplicate route", name))
        rows.append(
            Route(name, selector, cache, bank, meter, section, offset, words, animation)
        )

    def template(at, flags, buttons, reverse=False):
        # These are references to the local input grammar only.
        source = src.read("S_PL32A.BIN" if at == 0x3340 else "S_PL00A.BIN")
        words = list(struct.unpack_from("<8H", source, at))
        words[1], words[-1] = flags, buttons
        if reverse:
            words[4:7] = (
                [0x400, 0x1000, 0x1400] if at == 0x349C else [0x1000, 0x1400, 0x400]
            )
        return words

    def read(name):
        return script(src.root, name)

    if key == "haohmaru":
        tree = read("haohmaru_specials")
        require(literal(tree, "IDENTITY") == 65, "wrong source fighter")
        # Decode only literal entry labels and first load() calls. Executable
        # branches and follow-up phases still belong to the hand-written actor.
        actors = dict(loop(tree, "(value, label)", "dp_start"))
        labels = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "move_program":
                for first, second in zip(node.body, node.body[1:]):
                    if ast.unparse(first).startswith("a.begin(") and ast.unparse(
                        second
                    ).startswith("load("):
                        labels[ast.literal_eval(first.value.args[0])] = [
                            ast.literal_eval(a) for a in second.value.args
                        ]
        for i, (name, cache, sel, at, flags, cost) in enumerate(literal(tree, "MOVES")):
            load = labels[actors[sel]]
            base = load[0]
            anim = (
                literal(tree, "ACTOR_GROUP"),
                base,
                base + 2 if len(load) == 1 else base,
            )
            add(
                name,
                sel,
                cache,
                cost,
                0x76A0 + 16 * i,
                template(at, flags, 0x300, name == "tenha"),
                animation=anim,
            )
    elif key == "terry":
        revisions = loop(read("manual_feedback"), "(at, before, after)", "3478276")
        off = 0x351304
        for name, cache, sel, at, flags, buttons, air in literal(
            read("terry_native_inputs"), "MOVES"
        ):
            words = template(at, flags, buttons, name == "geyser")
            for address, before, after in revisions:
                if off == address:
                    require(tuple(words) == before, "Terry predecessor differs")
                    words = list(after)
            add(name, sel, cache, int(bool(flags & 256)), off, words, section="boot")
            off += 16
            if air:
                words[1] = 0x2000
                add(name + "_air", sel, cache, 0, off, words, section="boot")
                off += 16
    elif key == "kyo":
        off = 0x12ADAC
        for i, (name, sel, action, steps, buttons, flags) in enumerate(
            literal(read("kyo_commands"), "COMMANDS")
        ):
            hyper = action == 29
            # kyo_commands kept its old descriptor name when the R21
            # actor changed. Both strengths enter 14/90, recovery is 14/91.
            rush = sel == 6 and hyper
            if rush:
                require(name == "mushiki", "Kyo selector 6 descriptor changed")
            words = [3, flags, 5 if hyper else 0, 0, *steps, buttons]
            add(
                "rush" if rush else name,
                sel,
                32 + 8 * i,
                int(hyper),
                off,
                words,
                section="dat",
                bank="private",
                animation=(14, 90, 90) if rush else None,
            )
            off += 16
            if name in ("oniyaki", "kai", "oboro"):
                words[1] = 0x2000
                add(
                    name + "_air",
                    sel,
                    32 + 8 * i,
                    0,
                    off,
                    words,
                    section="dat",
                    bank="private",
                )
                off += 16
    elif key == "geese":
        for i, (sel, cache, at, flags, buttons) in enumerate(
            literal(read("geese_live_checkpoint"), "MOVES")
        ):
            # Input selector 10 shares the counter actor at selector 1.
            name = (
                "raging_storm",
                "deadly_rave",
                "reppuken",
                "jaeiken",
                "counter_k",
                "counter_p",
                "air_projectile",
                "rave_finish",
            )[i]
            add(
                name,
                1 if sel == 10 else sel,
                cache,
                int(bool(flags & 256)),
                0x7250 + 16 * i,
                template(at, flags, buttons),
            )
    elif key == "rock":
        for i, (sel, cache, at, buttons) in enumerate(
            literal(read("rock_super_checkpoint"), "MOVES")
        ):
            add(
                ("hyper_8", "hyper_7", "raging_storm")[i],
                sel,
                cache,
                1,
                len(raw) - 60 + i * 16,
                template(at, 0x9100, buttons),
                section="dat",
            )
    elif key == "rugal":
        tree = read("ultra_rugal")
        finder = next(
            n
            for n in tree.body
            if isinstance(n, ast.FunctionDef) and n.name == "move_input_descriptors"
        )
        for i, (name, sel, at, buttons, flags, cost) in enumerate(
            literal(finder, "rows")
        ):
            words = template(
                0x3340 if name == "god_press" else at,
                flags,
                buttons,
                name.startswith("god_lane_backward"),
            )
            add(name, sel + 32, 0x364 + i * 8, cost, 0x5228 + i * 16, words)
            if name == "reppuken":
                words[1] = 0x2000
                add("dark_smash", 38, 0x364 + i * 8, 0, 0x5308, words)
    elif key == "iori":
        tree = read("iori_fighter")
        desc = {
            name: (3, flags, cpu, 0, *dirs, buttons)
            for name, dirs, buttons, flags, cpu in loop(
                tree, "(name, dirs, buttons, flags, cpu)"
            )
        }
        for i, (name, sel, act, cache) in enumerate(literal(tree, "commands")):
            add(name, sel, cache, int(act == 29), 0x7F26 + 16 * i, desc[name])
        add("yami_barai", 0, 0x364, 0, 0x4950)
        add("oniyaki", 1, 0x374, 0, 0x5564)
        add("aoi_hana", 2, 0x36C, 0, 0x5F40)
        add("aoi_hana_repeat", 2, 0x36C, 0, 0x5F50)
    elif key == "joe":
        pairs = dict(loop(read("joe_remaining_specials"), "(sel, values)"))
        for sel, cache, offset in loop(
            read("joe_polish"), "(selector, cache, descriptor)"
        ):
            add(
                "hurricane_tiger" if sel == 4 else "double_cyclone",
                sel,
                cache,
                1,
                offset,
                pairs[sel],
            )
        add("tiger_kick", 0, 0x35C, 0, 0x4B44)
        add("golden_heel", 7, 0x36C, 0, 0x4B54)
        add("hurricane_upper", 1, 0x364, 0, 0x4998)
    elif key == "zero":
        tree = read("zero_hyper_inputs")
        names = literal(read("zero_hyper_resources"), "MOVES")
        for i, (name, sel, cost, buttons) in enumerate(
            zip(
                names,
                literal(tree, "SELECTORS"),
                literal(tree, "COSTS"),
                literal(tree, "BUTTONS"),
                strict=True,
            )
        ):
            # R18 explicitly changed Genmu's pair from 0x220 to both kicks.
            add(
                name.replace("-", "_"),
                sel,
                16 + i * 8,
                cost,
                0x6CAC + i * 16,
                template(
                    0x34EC if i == 1 else 0x34DC, 0x8100, 0x60 if i == 2 else buttons
                ),
                bank="hyper",
            )
        for i, (name, at, cache) in enumerate(
            [
                ("hadangeki", 0x348C, 16),
                ("ryuenjin", 0x349C, 32),
                ("raikousen", 0x349C, 32),
                ("sentsuizan", 0x34CC, 16),
                ("hienkyaku", 0x34AC, 48),
                ("hienkyaku_air", 0x34BC, 48),
            ]
        ):
            add(
                name,
                None,
                cache,
                0,
                0x5FA4 + 16 * i,
                template(at, 0x2000 if i in (2, 3, 5) else 0x1000, 0x360),
                bank="private",
            )
    require(rows, "no command binding for " + key)
    return rows
