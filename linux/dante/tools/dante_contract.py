"""Build the unbound Linux index from the compiled C17 controller. No game files."""
import argparse
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "dante-controls.json"
INDEX = ROOT / "dante-index.json"
HEADERS = ROOT / "ports/port/include"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def compile_probes(out):
    for name in ("unbound", "index"):
        subprocess.run([
            os.environ.get("CC", "cc"), "-std=c17", "-Wall", "-Wextra", "-Werror",
            "-pedantic", "-UNDEBUG", "-Iinclude", "-Iports/port/include",
            *[f"ports/port/game/dante_{n}.c" for n in ("controls", "moves", "runtime")],
            f"ports/tests/dante_{name}.c", "-o", str(out / f"dante_{name}"),
        ], cwd=ROOT, check=True)


def symbols(header, enum):
    # These public enums use sequential values or explicit integer masks.
    src = re.sub(r"/\*.*?\*/", "", (HEADERS / header).read_text(), flags=re.S)
    body = re.search(r"enum " + enum + r"\s*\{([^}]+)\}", src)[1]
    result = {}
    for field in body.split(","):
        name, sep, number = field.strip().partition("=")
        if not name:
            continue
        value = int(number, 0) if sep else len(result)
        require(value not in result, enum + " collision")
        result[value] = name.strip()
    return result


@cache
def buttons(mask):
    fields = re.findall(r"^#define\s+KEY_(LP|HP|LK|HK|A1|A2|START)\s+(0x\w+)",
                        (ROOT / "include/key.h").read_text(), re.M)
    keys = [name for name, word in fields if mask & int(word, 16)]
    require(len(keys) == mask.bit_count(), f"unknown button {mask}")
    return "+".join(keys) or None


def callbacks(name):
    if name.startswith(("STAND_", "LOW_")) or name in (
        "LAUNCHER", "AIR_LP", "AIR_MP", "AIR_HP", "AIR_LK", "AIR_MK", "AIR_HK"
    ):
        return ["TBL_ATCK_SET", "TBL_ATCK"]
    if "THROW" in name:
        return ["TBL_CATCH_CK", "TBL_CATCH_SET", "TBL_CATCH", "TBL_HOLD"]
    if name in ("MILLION_DOLLARS", "DEVIL_TRIGGER", "DEVIL_MUST_DIE"):
        return ["TBL_COM_CK", "TBL_SP_ATCK", "TBL_DELAY_CK"]
    return {
        "NONE": ["TBL_MAIN"], "WIN": ["TBL_WIN"], "ENTRY": ["TBL_APPEAR"],
        "TAG_HIT": ["TBL_T_KICK"], "TEAM_HYPER": ["TBL_SP_UNISON", "TBL_SP_GATTAI"],
        "DASH_FORWARD": ["TBL_DASH"], "DASH_BACK": ["TBL_NOKI"],
        "TAG_1": ["TBL_COM_CK"], "TAG_2": ["TBL_COM_CK"],
        "ASSIST_1": ["TBL_COM_CK"], "ASSIST_2": ["TBL_COM_CK"],
        "SUPER_JUMP": ["TBL_COM_CK"], "PUSHBLOCK": [], "TECH": [], "ROLL": [],
    }.get(name, ["TBL_COM_CK", "TBL_SP_ATCK"])


def timeline(move, legends):
    # Adjacent samples share a span only when EVERY field including cues matches.
    spans = []
    hits = {}
    samples = move.pop("samples")
    duration = move["startup"] + move["recovery"]
    if move["hits"]:
        duration += move["active"] + (move["hits"] - 1) * move["period"]
    require(len(samples) == move["end"] == duration, move["name"] + " duration")
    require(move["shape"] in legends["shape"], "unknown shape")
    cue_mask, window_mask = sum(legends["cue"]), sum(legends["window"])
    for t, row in enumerate(samples):
        phase, strike, reaction, damage, stop, effect, cues, miss, contact, attack, hurt = row
        require(phase in legends["phase"] and effect in legends["effect"]
                and reaction in legends["reaction"], "unknown sample code")
        require(not (cues & ~cue_mask or (miss | contact) & ~window_mask), "unknown flags")
        require(hurt[0] < hurt[2] and hurt[1] < hurt[3], "inverted hurt box")
        if strike:
            start = move["startup"] + (strike - 1) * move["period"]
            require(start <= t < start + move["active"] and stop == move["stop"], "strike timing")
            require(attack[0] < attack[2] and attack[1] < attack[3], "inverted attack box")
            require(hits.setdefault(strike, damage) == damage, "strike changed damage")
        else:
            require(not any(attack) and not damage and not stop, "leaked contact")
        if spans and spans[-1][2:] == row:
            spans[-1][1] = t + 1
        else:
            spans.append([t, t + 1, *row])
    require(list(hits) == list(range(1, move["hits"] + 1)), "missing strike")
    require(sum(hits.values()) == move["damage"], "damage budget")
    return spans


def build(manifest, source):
    require(manifest["schema"] == "mvc2.controls.v1" and manifest["fighter"] == "dante",
            "wrong control schema")
    moves = source["moves"]
    ids = {m["name"]: m["id"] for m in moves}
    require(len(moves) == len(ids) == source["action_count"], "action count")
    require(list(ids.values()) == list(range(len(moves))), "non-contiguous action IDs")
    require(source["reserved"] == 72 and ids["ENTRY"] == source["command_count"], "ID drift")
    legends = {key: symbols("dante_moves.h", "Dante" + key.title())
               for key in ("phase", "shape", "effect", "cue", "reaction")}
    legends["window"] = symbols("dante_controls.h", "DanteWindow")
    for m in moves:
        m["inputs"] = []
    unique = set()
    for i, row in enumerate(manifest["commands"]):
        key = (row["stance"], row["motion"], row["buttons"])
        require(key not in unique, "duplicate binding")
        unique.add(key)
        m = moves[row["state"]]
        require(row["name"] == m["name"].lower() and row["bars"] == m["bars"], "command drift")
        m["inputs"].append({"controls_row": i})
    for target, origin, air, motion, press, release, gate, low, high in source["contexts"]:
        route = dict(
            after=origin, stance="air" if air else "ground", motion=motion,
            press=buttons(press), release=buttons(release), gate=gate)
        if origin:
            route.update(first=low, last=high)
        if gate == "eligible_release_within_15":
            route.update(release=buttons(press), release_min_ticks=1, release_max_ticks=15)
        moves[target]["inputs"].append(route)
    for origin, target, air, direction, press, low, high in source["followups"]:
        name = moves[origin]["name"]
        gate = "follow"
        if name == "LAUNCHER":
            gate = "contact"
        elif "THROW" in name:
            gate = "confirmed_release"
        elif target == ids["WILD_STOMP"]:
            gate = "opponent_down"
        moves[target]["inputs"].append(dict(
            after=origin, stance="air" if air else "ground", motion=str(direction),
            press=buttons(press), first=low, last=high, gate=gate))
    events = {
        "ENTRY": "PL_APPEAR", "WIN": "N_WIN", "TAG_HIT": "N_CHANGE/type9",
        "PUSHBLOCK": "guard + PP in push window", "TECH": "caught + lateral + heavy in escape window",
        "ROLL": "recovery + 412 + attack",
    }
    for name, event in events.items():
        moves[ids[name]]["inputs"].append({"host_event": event})
    require(all(m["inputs"] for m in moves), "missing input route")
    slots = dict(re.findall(r"^#define\s+(TBL_\w+)\s+(\d+)", (ROOT / "include/pl_work.h").read_text(), re.M))
    redirects = {"TEAM_HYPER": "MILLION_DOLLARS", "MILLION_DOLLARS_EXTRA": "MILLION_DOLLARS",
                 "ASSIST_1": None, "ASSIST_2": None, "TAG_1": None, "TAG_2": None, "NONE": None}
    missing = {"profile", "dat", "art", "renderer", "contact_dispatch", "meter_dispatch",
               "dante.portrait.select", "dante.portrait.hud", "dante.palette",
               "dante.effect.impact", "dante.effect.block", "dante.effect.projectile",
               "dante.effect.blue_hyper", "dante.effect.projectile_cleanup"}
    for m in moves:
        name = m["name"]
        prefix = "dante." + name.lower()
        m["request"] = "DANTE_" + name
        m["callback_requirements"] = {c: int(slots[c]) for c in callbacks(name)}
        m["selector"] = None
        m["spans"] = timeline(m, legends)
        m["required"] = {}
        if name in redirects:
            m["presentation_owner"] = ids.get(redirects[name])
            m["spans"] = []  # no independent visual track for a request
            continue
        m["presentation_owner"] = m["id"]
        keys = {"animation": prefix + ".animation", "hurt_box": prefix + ".hurt"}
        for number in range(1, m["hits"] + 1):
            keys[f"hit_box_{number}"] = f"{prefix}.hit.{number}"
            keys[f"hit_data_{number}"] = f"{prefix}.damage.{number}"
        if "THROW" in name:
            keys["grip"] = prefix + ".grip"
            keys["victim"] = prefix + ".victim"
            m["damage_gate"] = "zero_on_grip_pay_only_on_confirmed_release"
        elif name == "DEVIL_MUST_DIE":
            m["damage_gate"] = "first_strike_hit_required_for_later_strikes"
        m["required"] = keys
        missing.update(keys.values())
    for k in ("idle", "walk", "crouch", "jump", "fall", "land", "guard", "hit_stun",
              "knockdown", "get_up", "ko", "assist_entry", "assist_exit", "tag_out"):
        missing.update((f"dante.{k}.animation", f"dante.{k}.hurt"))
    missing.update("dante.effect." + value[3:].lower() for n, value in legends["effect"].items() if n)
    require(source["assists"] == [ids[n] for n in ("JAM_SESSION", "CRYSTAL", "WEASEL_SHOT")], "assist drift")
    return {
        "schema": "dante.handoff.v1", "fighter": "dante", "reserved_id": source["reserved"],
        "native_id": None, "binding": "unassigned", "gameplay_verified": False,
        "controls": MANIFEST.name, "controls_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),
        "command_count": source["command_count"], "action_count": len(moves),
        "input_buffer": source["buffer"], "trigger_ticks": source["trigger_ticks"],
        "assist_request_ids": source["assists"], "assist_callback": int(slots["TBL_SP_ASSIST"]),
        "timing": "provisional logic ticks, zero based, excludes hit stop and pause",
        "coordinates": "facing right, [left,bottom,right,top], positive y up, provisional",
        "span_fields": ["first", "end_exclusive", "phase", "strike", "reaction", "damage_budget",
                        "stop", "effect", "cue_mask", "whiff_windows", "contact_windows", "hit_box", "hurt_box"],
        "legends": legends, "missing_bindings": sorted(missing), "moves": moves,
    }


def export(probes, check):
    controls = subprocess.check_output([probes / "dante_unbound"])
    require(MANIFEST.read_bytes() == controls, "dante-controls.json differs from the tested commands")
    index = build(json.loads(controls), json.loads(subprocess.check_output([probes / "dante_index"])))
    # Keep one line per move and one line per unresolved key in version control.
    moves = index.pop("moves")
    data = json.dumps(index, indent=2, sort_keys=True)[:-2] + ',\n  "moves": [\n'
    data += ",\n".join("    " + json.dumps(m, separators=(",", ":"), sort_keys=True) for m in moves)
    artifact = (data + "\n  ]\n}\n").encode()
    require(json.loads(artifact)["moves"] == moves, "index serialization")
    if check:
        require(INDEX.read_bytes() == artifact, "dante-index.json needs regeneration")
    else:
        INDEX.write_bytes(artifact)
    print(f"{len(moves)} actions, {len(json.loads(controls)['commands'])} flat commands, "
          f"{len(index['missing_bindings'])} unbound keys, {hashlib.sha256(artifact).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare committed files without changing them")
    parser.add_argument("--probes", type=Path, help="use already compiled test executables")
    args = parser.parse_args()
    if args.probes:
        export(args.probes.resolve(), args.check)
        return
    build_root = ROOT / ".dante-build"
    build_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build_root) as temp:
        compile_probes(Path(temp))
        export(Path(temp), args.check)


if __name__ == "__main__":
    main()
