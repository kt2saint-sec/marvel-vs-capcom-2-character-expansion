"""Correlate R21 policies, recorded callback traces and the re-read Linux pack."""

import ast
import re
import struct
from pathlib import Path

from .pack import animation_counts, require, seq, sha, u16, u32
from .routes import commands, literal, original, script
from .throw_audit import audit_throws

ROOT = Path(__file__).resolve().parents[2]
# Seven-word records from roster_tag_entry.compile_component, indexed by DC slot.
TAG = {
    "3B": 0x34B19C,
    "3C": 0x34B110,
    "3D": 0x34B12C,
    "3E": 0x34B180,
    "3F": 0x34B148,
    "40": 0x34B164,
    "41": 0x7AB8,
    "43": 0x38C3C8,
    "44": 0x39F5C8,
}
CALLBACKS = {
    1: "commands",
    8: "special",
    9: "grab",
    10: "throw_start",
    11: "throw",
    12: "held",
    13: "dhc",
    14: "tag",
    16: "leader",
    17: "participant",
    18: "assist",
    19: "counter",
}


def deployed_tag(src, slot, modules, anim, hits):
    data = modules if slot == "41" else [src.boot]
    ident, group, index, start, length, end, packed = record = struct.unpack_from(
        "<7I", data[0], TAG[slot]
    )
    require(
        ident == int(slot, 16)
        and all(struct.unpack_from("<7I", v, TAG[slot]) == record for v in data),
        "wrong tag slot",
    )
    at, frames = seq(anim, group, index)
    active = [i for i, f in enumerate(frames) if f[0]]
    require(
        at == start
        and length == len(frames)
        and active
        and active[-1] + 1 == packed & 255
        and end == at + 20 * active[-1]
        and active[-1] + 1 < length,
        "tag timeline",
    )
    override = packed >> 8
    require(
        bool(override) == (slot != "3F"), "missing/unexpected tag metadata override"
    )
    source_ids = {frames[i][0] for i in active}
    require(len(source_ids) == 1, "ambiguous tag hit")
    original_id = source_ids.pop()
    hit = override or original_id
    require(
        0 < hit < 128 and hits[28 * hit] and hits[28 * hit] == hits[28 * original_id],
        "tag damage",
    )
    if override:
        require(hits[28 * hit + 1] == 0x4A, "lost tag reaction")
    return dict(
        start=start,
        group=group,
        sequence=index,
        frame_attack=original_id,
        attack=hit,
        reaction=hits[28 * hit + 1],
        damage=hits[28 * hit],
        last_active=active[-1],
        recovery=active[-1] + 1,
    )


def assist_traces(src, slot):
    # Frozen observations, not a substitute for a partner callback.
    result = []
    for line in original(src.root, "logs/host-assist-r21.log").splitlines():
        if not line.startswith(slot + " "):
            continue
        match = re.fullmatch(
            r".. (\d) selector \((\d+), (\d+)\) act (\d+) n \d+ routes (\[.*?\]) hits (\[.*?\]) top .* err (.*)",
            line,
        )
        require(match, "unrecognized assist trace")
        choice, selector, strength, act = map(int, match.groups()[:4])
        require(choice == len(result), "bad assist order")
        timeline = ast.literal_eval(match[5])
        require(timeline and timeline[0][0] == 0, "missing assist start")
        result.append(
            dict(
                choice=choice,
                selector=selector,
                strength=strength,
                timeline=timeline,
                observed_hits=ast.literal_eval(match[6]),
                partial=act == 21 or match[7] != "None",
            )
        )
    require(len(result) == 3, "missing assist trace")
    if slot == "41":
        for row, (name, role, sel) in zip(
            result,
            literal(script(src.root, "haohmaru_specials"), "ASSISTS"),
            strict=True,
        ):
            require(row["selector"] == sel, "assist differs from Haohmaru builder")
            row.update(name=name, role=role)
    return result


def native_bindings(linux, key, report):
    # Match the explicit Linux table by symbol. Never index it by disc ID.
    sym = "G_" + key.upper()
    release = (linux / "ports/port/sdl/guest_images.inc").read_text()
    binding = re.findall(r"\[" + sym + r"\]\s*=\s*\{(\d+),\s*0x([a-f0-9]+)u\}", release)
    require(
        binding == [(str(report["bytes"]), report["crc32"])],
        "native pack binding mismatch",
    )
    throws = (linux / "src/dc/guest_throw.c").read_text()
    matches = re.findall(r"\[" + sym + r"\]\s*=\s*\{([\d, ]+)\}", throws)
    require(len(matches) == 1, "missing native throw route")
    reach, group, first, hit = map(int, matches[0].split(","))
    throw_seqs = {"haohmaru": [0, 3, 5], "rugal": [1, 6, 5]}.get(
        key, list(range(first, first + 3))
    )
    return dict(reach=reach, group=group, sequences=throw_seqs, first_hit=hit)


def compare_frames(src, raw, data, slot, routes):
    """Independently follow the original and repacked pointers, including loops."""
    before = struct.unpack_from("<14I", raw)
    after = struct.unpack_from("<14I", data)
    source = src.snk if slot == "3E" else raw[before[5] :]
    target = data[after[5] : after[6]]
    counts = dict(frames=0, hit_references=0, hurt_references=0, catch_references=0)
    for part in (2, 3, 6, 7, 8):
        size = 1024 if part == 3 else before[part + 1] - before[part]
        require(
            data[after[part] : after[part] + size]
            == raw[before[part] : before[part] + size],
            ("modified part", part),
        )
    summaries = {}
    for group, index in sorted(routes):
        start, frames = seq(source, group, index)
        dest, packed = seq(target, group, index)
        require(frames == packed, ("changed frames", group, index))
        size = 20 * len(frames)
        orig_loop = u32(source, start + size)
        loop = u32(target, dest + size)
        expected = (
            orig_loop + dest - start if start <= orig_loop < start + size else orig_loop
        )
        require(
            loop == expected
            and 0x16C <= loop <= len(target) - 20
            and not loop % 4
            and source[orig_loop : orig_loop + 20] == target[loop : loop + 20],
            ("changed loop", group, index),
        )
        hits = []
        grips = set()
        tick = 0
        for frame in frames:
            counts["frames"] += 1
            sprite = u32(frame, 4)
            box = u16(frame, 18)
            require(
                sprite == 0xFFFFFFFF or sprite < u32(data, after[1]) // 4,
                (group, index, "sprite"),
            )
            require(box * 16 < after[7] - after[6], (group, index, "frame box"))
            geometry = struct.unpack_from("<7H", data, after[6] + box * 16)
            for j, word in enumerate(geometry):
                rect = word & 0x1FFF
                if not rect:
                    continue
                kind = "hit" if j < 2 else "hurt" if j < 6 else "catch"
                if j == 1 and word & 0x8000:
                    kind = "catch"
                counts[kind + "_references"] += 1
                require(
                    rect * 8 < after[8] - after[7], ("bad rectangle", group, index, j)
                )
            if (geometry[0] or 0 < geometry[1] < 32768) and frame[0] & 127:
                hit = frame[0] & 127
                hits.append([tick, frame[2], hit, data[after[8] + hit * 28], box])
            grips.add(frame[16] & 127)
            tick += frame[2]
        summaries[f"{group}/{index}"] = dict(
            ticks=tick, frames=len(frames), attack_candidates=hits, grips=sorted(grips)
        )
    return dict(**counts, distinct_routes=len(summaries), timelines=summaries)


def inspect_fighter(src, key, raw, data, report):
    slot = report["source_id"]
    modules = [src.read(f"S_PL{slot}{letter}.BIN") for letter in "ABCDEF"]
    rows = commands(src, key, raw, modules)
    h = struct.unpack_from("<14I", data)
    hits = data[h[8] : h[9]]
    grips = data[h[3] : h[5]]
    require(
        len(grips) == 1024 and max(grips[4::8]) < 22, "bad caught pose in grip path"
    )
    tag = deployed_tag(src, slot, modules, data[h[5] : h[6]], hits)
    snap = [i for i in range(128) if hits[28 * i + 1] == 0x4C]
    require(len(snap) == 1 and hits[28 * snap[0]], "ambiguous snapback")
    snap_anim = {"3B": (14, 45), "44": (26, 0), "3E": (10, 5)}.get(slot, (10, 4))
    throw = native_bindings(src.linux, key, report)
    rect = throw["reach"]
    require(
        0 < rect < (h[8] - h[7]) // 8 and hits[28 * throw["first_hit"]], "unbound throw"
    )
    x, w, y, height = struct.unpack_from("<4h", data, h[7] + 8 * rect)
    require(w > 0 and height > 0, "empty throw reach")
    provenance = audit_throws(key, throw, data[h[5] : h[6]])
    throw.update(
        provenance=provenance,
        rectangle=[x, w, y, height],
        grip_records=128,
        grip_sha256=sha(grips),
        victim_poses=sorted(set(grips[4::8])),
    )
    assists = assist_traces(src, slot)
    all_routes = {(g, i) for g, n in animation_counts(slot).items() for i in range(n)}
    for entry in provenance:
        all_routes.add((throw["group"], entry["sequence"]))
        all_routes.update(entry.get("references", ()))
        if entry["kind"] in ("placeholder", "ground_reuse"):
            report["unsupported"].append(f'{entry["button"]} throw poses use {entry["kind"]}')
        elif entry.get("same_pose_order") is False:
            report["unsupported"].append(f'{entry["button"]} throw omits source poses')
    all_routes.update(
        [
            snap_anim,
            (tag["group"], tag["sequence"]),
            (19 if slot in ("3B", "44") else 26, 0),
            (19 if slot in ("3B", "44") else 26, 7),
        ]
    )
    for row in assists:
        all_routes.update((g, i) for _, g, i in row["timeline"])
    for row in rows:
        if row.animation:
            g, lo, hi = row.animation
            all_routes.update([(g, lo), (g, hi)])
    table = {"41": 0x5134, "43": 0x3E40}.get(slot, 0x350C)
    callbacks = {}
    for idx, name in CALLBACKS.items():
        addresses = [u32(m, table + 4 * idx) for m in modules]
        require(
            all(a >> 24 in (0x0C, 0x8C, 0xAC) and not a % 2 for a in addresses),
            (name, "bad callback address"),
        )
        callbacks[name] = dict(slot=idx, placements=len(addresses), converted=False)
    windows = list(src.boot[0x13EBD3 : 0x13EBD3 + 32])
    pl_com = (src.linux / "src/pl_com.c").read_text()
    match = re.search(r"com_time_tbl\[32\]\s*=\s*\{([^}]+)\}", pl_com)
    require(
        match and windows == [int(x) for x in re.findall(r"\d+", match[1])],
        "motion clock mismatch",
    )
    missing = {
        "terry": "Projectile ownership, air routing, charge and follow-up admission",
        "kyo": "Rekka token, heavy selector 11 and running grab branches",
        "iori": "Rekka gate, capture schedule and super follow-up",
        "rock": "Ordinary special command bindings and paired counters",
        "geese": "Counter strength dispatch and Rave follow-up gate",
        "joe": "Mash, taunt, team-only Screw Upper and projectile children",
        "haohmaru": "Projectile, follow-up and flash logic remain native actor responsibilities",
        "rugal": "God Lane variants, projectile reflection and paired release",
        "zero": "R18 strength classifier, Buster release and Sougenmu history",
    }
    report.update(
        commands=[row.record() for row in rows],
        meter_unit="bars for ordinary ingress only",
        direction_timers=windows,
        tag=tag,
        snapback=dict(
            group=snap_anim[0],
            sequence=snap_anim[1],
            attack=snap[0],
            damage=hits[28 * snap[0]],
        ),
        native_throw=throw,
        assist_observations=assists,
        callbacks=callbacks,
        regression=compare_frames(src, raw, data, slot, all_routes),
        validation_errors=[],
        gameplay_verified=False,
    )
    report["unsupported"].extend(
        [
            missing[key],
            "CPU decisions and compiled effects",
            "Assist controller, counter and DHC scheduling",
            "Full match timing, cancellation, collision and recovery",
        ]
    )
    if any(a["partial"] for a in assists):
        report["unsupported"].append("R21 assist trace incomplete for choice 2")
    if key == "zero":
        threshold = literal(script(src.root, "zero_projectile_inputs"), "THRESHOLDS")
        for m in modules:
            for off, stance in ((0x6004, 0x1000), (0x600E, 0x2000)):
                require(
                    struct.unpack_from("<5H", m, off)
                    == (threshold[0], stance, 0, 0, 0x300),
                    "Buster charge record",
                )
        report["charge"] = dict(steps=threshold, buttons=0x300, release_converted=False)
