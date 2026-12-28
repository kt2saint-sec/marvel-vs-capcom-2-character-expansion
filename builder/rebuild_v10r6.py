#!/usr/bin/env python3
"""Private MVC2 USA T1212N V1.001 rebuild. Requires your local combined Zero v10 repository.
Run with python3 -IB and provide the repository root and either --build NEW_DIRECTORY
or --verify EXISTING_DIRECTORY. No network, emulator, Git or external package access.
"""

import argparse, hashlib, json, shutil, struct, sys
from pathlib import Path
from hashlib import sha256

if not __debug__:
    raise RuntimeError("Do not disable safety checks with -O.")
sys.dont_write_bytecode = True
TRACK = "Marvel vs. Capcom 2 (USA) (Track 3).bin"
REPORT_SHA = "3957998bbfc031a8856160b0a7adbb47a24976174816ebde2f04844f31d663f0"
FINAL_TRACK = "d2b9c131e947035a5589e4004c95d3fcc2674a462826854aa8dec563e5e8119d"
FINAL_REPORT = "a70726e7a4d61b5b7596127c301f4714f5a9fc4261b99072e2c2b56a8197395c"
FIGHTERS = ("3B", "3C", "3D", "3E", "3F", "40", "41", "43", "44")
DEPENDENCIES = {
    "tools/disc_sectors.py": "b3aaad1cb733b462752ab558ea1ebc88ea2599aecf558d07793d0cbc841ce9bb",
    "tools/iso_patch.py": "375bcbf14be8eff5c2ad6c61277476bca3bde9656876bd93f0f61060497a7a3c",
    "tools/build_community_base.py": "0b5e118d1c53671bbe7b7f4503b64a97ae2b8b9ecf229ef181a1783ffabecd8d",
    "tools/terry_program.py": "55283262fc32f83c1c3324bb93bd6023fd3a3a6f44e1665ffc1b1a5df1ed6cbc",
    "tests/test_four_team_program.py": "656b2bbf8d99e36a5671b239a49bd41b00556de8debcc3a725e287e21b913729",
    "tests/test_training_display.py": "065f8b4bf64554b4174ced984f756d91842a7020d1cd963c0d03dd412879420d",
    "tests/test_roster_native_masks.py": "b54c9317c64b62e615a4320e0f49278dbedafabb1fbdcf4a2686665356fc2c25",
}

# Run the module initializer twice with its own allocated callback table.


def entry(raw, v):
    i = "ABCDEF".index(v)
    a = 0x8C268340 + 0x5A4 * i
    t = 0x8C289BD8 + 0x70 * i
    c = ProgramCPU(b"")
    r = c.publish(raw, load_base(v), a, t, i)
    assert c.publish(raw, load_base(v), a, t, i) == r
    assert struct.pack("<28I", *r) in raw
    for x in r:
        if x:
            assert x >> 24 in (0x8C, 0x0C, 0xAC) and x % 2 == 0, hex(x)
    return r


# r1. Relocate the two live entry constants out of the taunt code.


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def repair(raw, v):
    base = load_base(v)
    if sha(raw) != META["installed_files"][f"S_PL3B{v}.BIN"]["sha256"]:
        raise ValueError("Wrong Terry input or already patched")
    if struct.unpack_from("<HI", raw, 0xC6) != (0x255, 0x1E90348):
        raise ValueError("Unexpected predecessor literal conflict")
    # The original assignment at 0006 reads the actor offset at C6, and the
    # callback copy loop needs a pointer at C8. Both were reused by taunt.
    # Move their literal pools to unused alignment after the last taunt jump
    # (1D2, delay at 1D4) and the first retired word beyond blue's code (2E4).
    out = bytearray(raw)
    assert struct.unpack_from("<HHH", raw, 0) == (0x9061, 0xE570, 0xD730)
    assert struct.unpack_from("<3H", raw, 0x1D2) == (0x432B, 0x6EF6, 0x0009)
    assert struct.unpack_from("<I", raw, 0x2E4) == (base + 0x34BC,)
    struct.pack_into("<H", out, 0, 0x9000 | ((0x1D6 - 4) // 2))
    struct.pack_into("<H", out, 4, 0xD700 | ((0x2E4 - 8) // 4))
    struct.pack_into("<H", out, 0x1D6, 0x428)
    struct.pack_into("<I", out, 0x2E4, base + 0x350C)
    assert {i for i, (a, b) in enumerate(zip(raw, out)) if a != b} == {0, 4, 0x1D6, 0x1D7, 0x2E4, 0x2E5}
    return bytes(out)


def verify(old, new, v):
    i = "ABCDEF".index(v)
    base = load_base(v)
    actor = 0x8C268340 + i * 0x5A4
    table = 0x8C289BD8 + i * 0x70
    expected = struct.unpack_from("<28I", old, 0x350C)
    try:
        ProgramCPU(b"").publish(old, base, actor, table, i)
    except AssertionError as exc:
        assert exc.args[0] == (hex((actor + 0x255) & 0xFFFFFF), 4), exc
        print(v, "original fails on unaligned read", hex(actor + 0x255))
    else:
        raise RuntimeError("Old initializer unexpectedly succeeded")
    c = ProgramCPU(b"")
    for slot in (table, 0x8C530164 + i * 0x100):
        for _ in range(2):
            assert c.publish(new, base, actor, slot, i) == expected
    for wrong in (new, old[:-1]):
        try:
            repair(wrong, v)
        except ValueError:
            pass
        else:
            raise RuntimeError("Wrong revision permitted")
    print(v, "all 28 callbacks published twice across two allocated addresses")


# r2. Rock and Geese accept both grounded postures during a dash cancel.

DASH = {
    "3E": (0x4726, "4c00 0388 0189 13a0 0900 1690 4c00 0088 0189 0da0 0900 1190 4c00 0a88 018b 04a0"),
    "3F": (0x7BE0, "0388 0189 15a0 0900 1990 4c00 0c60 0088 0189 0ea0 0900 1390 4c00 0c60 0a88 018b"),
}


def dash_fix(raw, ident, v):
    name = f"S_PL{ident}{v}.BIN"
    if sha(raw) != META["retained_fighter_files"][name]["sha256"]:
        raise ValueError("Wrong revision or repeat repair " + name)
    at, guard = DASH[ident]
    if raw[at - 14 : at + 18] != bytes.fromhex(guard):
        raise ValueError("Wrong posture guard " + name)
    # Replace cmp/eq #0,r0 with tst #0xFE,r0. T=1 exclusively for posture
    # 0 (standing) and 1 (crouch), retaining the guard for 2 (air) and higher.
    new = raw[:at] + struct.pack("<H", 0xC8FE) + raw[at + 2 :]
    assert len(raw) == len(new)
    assert [i for i, (x, y) in enumerate(zip(raw, new)) if x != y] == [at, at + 1]
    return new


# r3. Geese recognizes pending Team Hyper leader mode.

GEESE_PINS = dict(
    zip(
        "ABCDEF",
        (
            "6a01b906cd1b7978f667e1e4ad94126567eff026547782b332f84d6cb867e69c",
            "2894a8b71ef72e630f08766f7b727197d762dc05331ef987dfcd304cb0ce499d",
            "362c590ea643da580f5afd6dd609aef3c93db3563fafc4b85f8aff4732d56825",
            "1d06db917c4517862752598e146674005a8394a4cf706a55d511aaa624bd4cb2",
            "07b3ad81e2375d3f707aa50664dad500ed05a8322f1a3c5afb886804ae8186d7",
            "14c93003f07466d1e4755ce0301ab20f6620806bd779053a5ffe8176fe2ecb01",
        ),
    )
)


def team_hyper(raw, v):
    if v not in GEESE_PINS or sha256(raw).hexdigest() != GEESE_PINS[v]:
        raise ValueError("Expected unmodified v10 Geese bank " + str(v))
    # Native 8C04445A calls callback40 BEFORE copying actor254 to 255.
    # Keep all previous actor identity, action, selector and strength checks.
    # Compact near branches leave room for the native pending-leader check.
    original = (
        0x8B01,
        0xA004,
        0x0009,
        0x8807,
        0x8901,
        0xA029,
        0x0009,
        0x902E,
        0x00EC,
        0x8804,
        0x8B01,
        0xA012,
        0x0009,
        0x8805,
        0x8B01,
        0xA00E,
        0x0009,
        0x8806,
        0x8901,
        0xA01B,
        0x0009,
    )
    words = (
        0x8901,
        0x8807,
        0x8B2C,  # Selector 3 or 7, else reject at 76DE.
        0x9032,
        0x00EC,  # Read mode255 via original literal 76EC.
        0x8804,
        0x8917,
        0x8805,
        0x8915,  # 4/5 -> strong at 76BC.
        0x8806,
        0x8909,  # 6 -> DHC with original strength at 76A8.
        0xE103,
        0x3012,
        0x8921,  # Unsigned modes >=3 -> reject.
        0x9027,
        0x70FF,
        0x00EC,  # Mode 0/1/2 -> read request254.
        0x8804,
        0x8B1C,  # Require pending Team Hyper leader request.
        0xA00A,
        0x0009,
    )  # Use strong path; preserve 255 until return.
    if struct.unpack_from("<21H", raw, 0x767E) != original:
        raise ValueError("Geese initializer bytes differ")
    out = bytearray(raw)
    struct.pack_into("<21H", out, 0x767E, *words)
    return bytes(out)


def combine(raw, ident, v):
    final = dash_fix(raw, ident, v)
    if ident == "3E":
        return final
    assert ident == "3F"
    team = team_hyper(raw, v)
    assert len(team) == len(raw)
    assert raw[:0x767E] == team[:0x767E] and raw[0x76A8:] == team[0x76A8:]
    assert sum(a != b for a, b in zip(raw, team)) == 35
    output = final[:0x767E] + team[0x767E:0x76A8] + final[0x76A8:]
    assert output[:0x7BE0] == team[:0x7BE0] and output[0x7BE2:] == team[0x7BE2:]
    print("Geese", v, "Team Hyper + grounded posture", sha(output))
    return output


# r4. Route dash cancellations into original ground callbacks for Terry, Haohmaru and Ultra Rugal.

TABLES = {
    "3B": (0x350C, 0x7750, 0x7EC0, 0x8000),
    "41": (0x5134, 0x58C0, 0x7B58, 0x7B58),
    "43": (0x3E40, 0x457C, 0x7FD0, 0x7FD0),
}


def stub(previous):
    # Touch only caller-saved R0..3, T. Offset 0x1d0 is a little-endian
    # (action, previous-action) pair. Subtract 0x0a14 then swap low bytes
    # to map (20,10)/(20,11) to 0/1. OR posture, reject unsigned >1.
    # Offset 0x1ff has to be exactly 3, then store its difference from 3.
    # Chain directly to the original callback with actor in R4.
    return struct.pack(
        "<22HI",
        0x9012,
        0x014D,
        0x9211,
        0x3128,
        0x6118,
        0x7029,
        0x024C,
        0x212B,
        0xE201,
        0x3126,
        0x8905,
        0x7006,
        0x014C,
        0x71FD,
        0x2118,
        0x8B00,
        0x0414,
        0xD302,
        0x432B,
        0x0009,
        0x01D0,
        0x0A14,
        previous,
    )


def add(raw, ident, v):
    name = f"S_PL{ident}{v}.BIN"
    pin = (META["installed_files"] | META["retained_fighter_files"])[name]
    if sha(raw) != pin["sha256"]:
        raise ValueError("Unexpected program " + name)
    if ident == "3B":
        raw = repair(raw, v)
    table, target, origin, size = TABLES[ident]
    assert len(raw) == size and origin + 48 <= 0x8000 and not any(raw[origin : origin + 48])
    previous = struct.unpack_from("<I", raw, table + 8)[0]
    assert previous == (load_base(v) | (0 if ident == "3B" else 0x80000000)) + target, hex(previous)
    new_pc = previous - target + origin
    out = bytearray(raw)
    out[origin : origin + 48] = stub(previous)
    struct.pack_into("<I", out, table + 8, new_pc)
    assert len(out) <= 0x8000 and out[origin : origin + 48] == stub(previous)
    assert [i for i, (x, y) in enumerate(zip(raw, out)) if x != y and i < origin] == [table + 8, table + 9]
    assert out[origin + 48 :] == raw[origin + 48 :]
    return bytes(out)


KINDS = ("3B", "3E", "3F", "41", "43")


def module(old, f, v):
    if f in TABLES:
        return add(old, f, v)
    return combine(old, f, v)


# r5. Iori and Joe wait for leader mode before activating a team super.

TEAM_PINS = {
    ("3D", "A"): "3f83009f1f4396a619ff6084743075e9fd6faf0828caaca2f980c30c10fc6785",
    ("3D", "B"): "4a5a962e37a617fb29a5be3ae4bc725a2bdffe53f781d343cf62dd02da944162",
    ("3D", "C"): "f4055a86b697341281815957f23531ef1b2d1898f004b847826448a7ff96e6bc",
    ("3D", "D"): "b69f4fbcb9bb622e0f8ab431b445ce5847ccfdf67d0180bf507ba43c0707ef57",
    ("3D", "E"): "ada1a4dac67675404ccb4792481fb31e432fea896ba747787d9858e39c05133f",
    ("3D", "F"): "7013a5ac46f08b6620ec553326a1ba2423ed77657e7094360badb7c56ca232df",
    ("40", "A"): "73e839ece7fb16906d434423df08dba45fb1bec06d6539c454044efd3940bdd2",
    ("40", "B"): "38dd4ce169ec4ddd45754e5577d02be48f8fa8c5f418a1e40978c07ead2f4a4a",
    ("40", "C"): "9d06ff5aacba9d980c3bc3475854721c8ef2f94a9c723a50c53360148b080e17",
    ("40", "D"): "a6459741e854d84d03d0c883c02e70ad19fc3f926adabcea7ec83cff8cc53e24",
    ("40", "E"): "f3b63dc49eebb1e996dadec2c92d9ed5eac5bbeff6abf7eb13d8960509c8cf00",
    ("40", "F"): "61d150c4582eab55d4187a065d12282895ad53440c13752f97436b042dd3fe89",
}
START = 0x200


def team(raw, v, ident):
    if TEAM_PINS.get((ident, v)) != sha256(raw).hexdigest():
        raise ValueError(f"Expected unmodified v10 {ident} bank {v}")
    base = tp.load_base(v) | 0x80000000
    old20 = base + (0x7F80 if ident == "3D" else 0x7998)
    old40 = 0x8C36AC68
    init = base + (0x7B64 if ident == "3D" else 0x7658)
    a = tp._SH4Block(base + START - tp.ORIGINAL_LENGTH)
    w = a.word

    def save():
        w(0x2FE6)
        w(0x4F22)
        w(0x6E43)

    def ret():
        w(0x4F26)
        w(11)
        w(0x6EF6)

    def call(name, target):
        a.literal(name, target, 3)
        w(0x430B)
        w(0x64E3)

    def tail(name, target):
        a.literal(name, target, 3)
        w(0x64E3)
        w(0x4F26)
        w(0x432B)
        w(0x6EF6)

    def get(f):
        a.field(f)
        w(0x00EC)
        w(0x600C)

    def equal(f, v, l):
        get(f)
        w(0x8800 | v)
        a.if_false(l)

    def put(f, v):
        a.field(f)
        w(0xE200 | v)
        w(0x0E24)

    # 04445A invokes 40 before setting mode255=4. Delay only a pending
    # leader's own activation until actor20, once mode 4 has been published.
    a.begin("leader")
    save()
    equal(0x254, 4, "leader_prev")
    get(0x255)
    w(0xE103)
    w(0x3012)
    a.if_true("leader_prev")
    equal(1, int(ident, 16), "leader_prev")
    # Same life and meter gates as roster_team_services.leader.
    a.field(0x420)
    w(0x00ED)
    w(0x4015)
    a.if_false("reject")
    a.field(0x40C)
    w(0x02EE)
    w(0x2228)
    a.if_true("reject")
    w(0x6220)
    w(0x622C)
    w(0x2228)
    a.if_true("reject")
    w(0xE51D)
    call("enter", 0x8C0530D8)
    put(5, 0)
    put(6, 0)
    put(7, 0)
    put(0x1E9, 0x7F)
    w(0xE001)
    ret()
    a.label("reject")
    w(0xE000)
    ret()
    a.label("leader_prev")
    tail("old40", old40)
    a.pool()
    a.begin("actor")
    save()
    equal(0x1E9, 0x7F, "prev")
    equal(0x255, 4, "prev")
    equal(0x1D0, 29, "prev")
    w(0xE500)
    call("initialize", init)
    get(0x1E9)
    w(0x887F)
    a.if_false("prev")
    put(0x1E9, 0)
    tail("finish", 0x8C051648)
    a.label("prev")
    tail("actor_prev", old20)
    a.pool()
    code, labels = a.finish()
    if START + len(code) > 0x380:
        raise ValueError("Retired command area overflow")
    for at in range(0, len(raw) - 3, 2):
        if 0x1C <= at < 0x48E:
            continue
        ptr = struct.unpack_from("<I", raw, at)[0] & 0x1FFFFFFF
        if (base & 0x1FFFFFFF) + START <= ptr < (base & 0x1FFFFFFF) + START + len(code):
            raise ValueError(f"Live pointer at {at:X} into retired code")
    out = bytearray(raw)
    out[START : START + len(code)] = code
    for slot, old, new in ((0x352C, old20, "actor"), (0x354C, old40, "leader")):
        if struct.unpack_from("<I", raw, slot)[0] != old:
            raise ValueError("Unexpected old callback")
        struct.pack_into("<I", out, slot, base + START + labels[new])
    return bytes(out)


EXTRA = ("3D", "40")


def revised(raw, f, v):
    if f not in EXTRA:
        return module(raw, f, v)
    data = team(raw, v, f)
    assert len(data) == len(raw)
    changed = {i for i, (a, b) in enumerate(zip(raw, data)) if a != b}
    assert changed <= set(range(0x200, 0x380)) | set(range(0x352C, 0x3530)) | set(range(0x354C, 0x3550))
    return data


# r6. Keep the Power Wave cosmetic object from overwriting its neighbour.

OFFSET = 0x586C
GUARD = bytes.fromhex("58e0 de01 160e 5090 dc02 240e 20e0 ec00 c030 0189 1ba0")


def wave(raw, v):
    if (
        v not in tuple("ABCDEF")
        or sha256(raw).hexdigest() != META["installed_files"][f"S_PL3B{v}.BIN"]["sha256"]
    ):
        raise ValueError("Requires an unmodified v10 Terry module in the requested bank")
    if raw[OFFSET - 10 : OFFSET + 12] != GUARD or struct.unpack_from("<H", raw, 0x590C)[0] != 0x1D2:
        raise ValueError("Unexpected cosmetic follow routine")
    # The auxiliary is a 0x1d0-byte class1 object. Copying owner+1d2 to
    # cosmetic+1d2 overwrites the next object's collision-team field.
    # Remove only that store. Native 0602F0 already inherits the sprite
    # orientation in 130/132. Position, scales, attack and side remain intact.
    return raw[:OFFSET] + b"\x09\x00" + raw[OFFSET + 2 :]


def final(raw, f, v):
    data = revised(raw, f, v)
    if f != "3B":
        return data
    src = wave(raw, v)
    assert len(raw) == len(src) == len(data)
    assert [i for i, (a, b) in enumerate(zip(raw, src)) if a != b] == [0x586C, 0x586D]
    assert data[0x586C:0x586E] == raw[0x586C:0x586E] == b"\x24\x0e"
    assert src[0x586C:0x586E] == b"\x09\x00"
    return data[:0x586C] + src[0x586C:0x586E] + data[0x586E:]


def batch6(src):
    return prepare(src, KINDS + EXTRA, final, {f: [8, 16] for f in EXTRA})


# Validate all preimages, compose the expected changes, and audit every program.


def prepare(src, serials=KINDS, patch=module, slots=None):
    for name, pin in META["output_files"].items():
        if digest(src / name) != pin["sha256"]:
            raise ValueError("Wrong v10 input " + name)
    changes = []
    with (src / TRACK).open("rb") as fh:
        track = DataTrack(fh, 45000, fh.seek(0, 2))
        for f in serials:
            for v in "ABCDEF":
                name = f"S_PL{f}{v}.BIN"
                rec, raw = read_file(track, name + ";1")
                assert (
                    sha(raw) == (META["installed_files"] | META["retained_fighter_files"])[name]["sha256"]
                )
                new = patch(raw, f, v)
                for bad in (new, raw[:-2]):
                    try:
                        patch(bad, f, v)
                    except ValueError:
                        pass
                    else:
                        raise AssertionError("Wrong revision or reapplication")
                if f == "3B":
                    verify(raw, repair(raw, v), v)
                before = entry(repair(raw, v) if f == "3B" else raw, v)
                after = entry(new, v)
                diffs = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
                assert diffs == (slots or {}).get(f, [2] if f in TABLES else []), (f, v, diffs)
                assert len(new) <= 0x8000 and len(new) - len(raw) == (48 if f in ("41", "43") else 0)
                print(name, "bytes", len(new), "callbacks changed", diffs, sha(new))
                changes.append(dict(name=name + ";1", extent=rec.extent, original=raw, replacement=new))
        edits, reports = plan_files(track, changes)
    sectors = len(edits)
    payload = sum(len(e["user_patch_offsets"]) for e in edits)
    logical = sum(len(row["changed_payload_offsets"]) for row in reports)
    directory = sum(len(row["directory_size_fields"]) for row in reports)
    actual = sum(sum(a != b for a, b in zip(e["before"][16:2064], e["after"][16:2064])) for e in edits)
    assert logical + 8 * directory == payload and (directory, logical, actual) == (12, 4562, 4598)
    print(
        sectors,
        "sectors",
        payload,
        "planned positions",
        logical,
        "program bytes changed,",
        actual - logical,
        "directory bytes changed in",
        directory,
        "size fields",
    )
    return changes, edits, reports, sectors, payload


def audit(dst, serials=KINDS, patch=module):
    with (dst / TRACK).open("rb") as fh:
        track = DataTrack(fh, 45000, fh.seek(0, 2))
        assert sha(read_file(track, "1ST_READ.BIN;1")[1]) == META["boot_sha256"]
        for f in FIGHTERS:
            for v in "ABCDEF":
                name = f"S_PL{f}{v}.BIN"
                raw = read_file(track, name + ";1")[1]
                if f in serials:
                    assert (
                        sha(raw)
                        == json.loads((dst / "roster-repair.json").read_text())["module_hashes"][
                            name + ";1"
                        ]
                    )
                else:
                    assert (
                        sha(raw)
                        == (META["installed_files"] | META["retained_fighter_files"])[name]["sha256"]
                    )
                entry(raw, v)
    print("Verified 54 read-back module entries twice and boot hash")


def save(src, dst, changes, edits, reports, sectors, payload):
    dst.mkdir(mode=0o700)
    for name in META["output_files"]:
        shutil.copyfile(src / name, dst / name)
    with (dst / TRACK).open("r+b") as f:
        for e in edits:
            f.seek(e["track_offset"])
            assert f.read(2352) == e["before"]
            f.seek(e["track_offset"])
            f.write(e["after"])
        f.flush()
        track = DataTrack(f, 45000, (dst / TRACK).stat().st_size)
        for e in edits:
            verify_mode1(track.raw(e["lba"]))
        for change in changes:
            assert read_file(track, change["name"])[1] == change["replacement"]
    with (src / TRACK).open("rb") as a, (dst / TRACK).open("rb") as b:
        for edit in sorted(edits, key=lambda e: e["track_offset"]):
            while a.tell() < edit["track_offset"]:
                n = min(8 << 20, edit["track_offset"] - a.tell())
                assert a.read(n) == b.read(n)
            assert a.read(2352) == edit["before"] and b.read(2352) == edit["after"]
        while data := a.read(8 << 20):
            assert data == b.read(len(data))
        assert b.read() == b""
    assert digest(src / TRACK) == META["output_files"][TRACK]["sha256"]
    output = {name: digest(dst / name) for name in META["output_files"]}
    assert all(output[n] == p["sha256"] for n, p in META["output_files"].items() if n != TRACK)
    report = {
        "parent": META["output_files"][TRACK]["sha256"],
        "files": output,
        "edits": reports,
        "module_hashes": {q["name"]: sha(q["replacement"]) for q in changes},
    }
    (dst / "roster-repair.json").write_text(json.dumps(report, indent=2) + "\n")
    print(
        f"{sectors} sectors, {payload} planned positions checked and isolated. New Track 3", output[TRACK]
    )


def configure(root):
    global META, ProgramCPU, DataTrack, verify_mode1, plan_files, read_file, load_base, tp
    for filename, expected in DEPENDENCIES.items():
        if digest(root / filename) != expected:
            raise ValueError("Source tooling differs: " + filename)
    sys.path[:0] = [str(root / "tools"), str(root / "tests")]
    import terry_program as tp
    from test_four_team_program import ProgramCPU
    from disc_sectors import DataTrack, verify_mode1
    from iso_patch import plan_files
    from build_community_base import read_file
    from terry_program import load_base

    src = root / "build/mvc2-all-characters-zero-v10"
    metadata = src / "zero-polished-roster-build.json"
    if digest(metadata) != REPORT_SHA:
        raise ValueError("Wrong combined Zero v10 build report")
    META = json.loads(metadata.read_text())
    return src


def check_image(src, dst, batch):
    changes, edits, _, _, _ = batch
    if digest(dst / "roster-repair.json") != FINAL_REPORT:
        raise ValueError("Output report differs from reviewed v10r6")
    for name, pin in META["output_files"].items():
        if digest(src / name) != pin["sha256"]:
            raise ValueError("Source changed: " + name)
        wanted = FINAL_TRACK if name == TRACK else pin["sha256"]
        if digest(dst / name) != wanted:
            raise ValueError("Wrong output file: " + name)
    with (dst / TRACK).open("rb") as stream:
        image = DataTrack(stream, 45000, stream.seek(0, 2))
        for edit in edits:
            sector = image.raw(edit["lba"])
            verify_mode1(sector)
            assert sector == edit["after"]
        for change in changes:
            assert read_file(image, change["name"])[1] == change["replacement"]
        pins = META["installed_files"] | META["retained_fighter_files"]
        for f in FIGHTERS:
            name = "PL" + f + "_DAT.BIN"
            assert sha(read_file(image, name + ";1")[1]) == pins[name]["sha256"]
    audit(dst, KINDS + EXTRA, final)
    print(
        "PASS. Source and output hashes, 91 checked Mode 1 sectors, 42 repaired programs, 9 unchanged DATs."
    )
    print("Track 3 SHA-256", FINAL_TRACK)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original marvelvscapcommod repository root")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--build",
        type=Path,
        metavar="NEW_DIRECTORY",
        help="Create a new private image outside the source tree",
    )
    group.add_argument(
        "--verify",
        type=Path,
        metavar="EXISTING_DIRECTORY",
        help="Read and verify a prior v10r6 build without writing",
    )
    args = parser.parse_args()
    root = args.source.resolve(strict=True)
    target = args.build or args.verify
    if args.build and (target.exists() or target.is_symlink()):
        parser.error("An existing output or link cannot be replaced")
    dst = target.resolve()
    if args.build and (dst.is_relative_to(root) or not dst.parent.is_dir()):
        parser.error("Supply a new directory outside the source tree, under an existing parent")
    if args.verify and not dst.is_dir():
        parser.error("Verification requires the existing output directory")
    src = configure(root)
    batch = batch6(src)
    assert batch[3:] == (91, 4658)
    if args.build:
        save(src, dst, *batch)
    check_image(src, dst, batch)


if __name__ == "__main__":
    main()
