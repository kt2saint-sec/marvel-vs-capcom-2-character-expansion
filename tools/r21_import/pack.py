"""FILE_PART conversion and checks derived from the mod's pack_guest_dat.py."""

import hashlib
import struct
import zlib

CAP = 0x160000


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def put(b, pos, v):
    struct.pack_into("<I", b, pos, v)


def u16(b, pos):
    return struct.unpack_from("<H", b, pos)[0]


def u32(b, pos):
    return struct.unpack_from("<I", b, pos)[0]


def seq(a, g, s):
    table = u32(a, 256 + g * 4)
    require(table >= 0x16C and not table % 4, (g, s, "missing table"))
    start = u32(a, table + 4 * s)
    require(start >= 0x16C and not start % 4, (g, s, "missing sequence"))
    rows = []
    for offset in range(start, min(len(a) - 19, start + 256 * 20), 20):
        row = a[offset : offset + 20]
        rows.append(row)
        if row[3] & 128:
            return start, rows
    raise ValueError((g, s, "unterminated sequence"))


def rebase_anim(src, base_end):
    # Private release added intros and several victory tables after CPU4
    # using offsets from CHAR_DATA. Keep the original section intact and
    # remap those exact sequences plus their end branches into section 5.
    a = bytearray(src[:base_end])
    remap = {}

    def move(grp, ent):
        at, rows = seq(src, grp, ent)
        require(at >= 0x16C and rows, "expected at >= 0x16C and rows")
        if at < base_end:
            return at
        if at not in remap:
            n = len(rows) * 20
            end = u32(src, at + n)
            require(
                at <= end < at + n and (end - at) % 20 == 0,
                "expected at <= end < at + n and (end - at) % 20 == 0",
            )
            remap[at] = len(a)
            a.extend(src[at : at + n] + struct.pack("<I", remap[at] + end - at))
        return remap[at]

    put(a, u32(a, 0x148), move(18, 0))
    if u32(src, 0x168) >= base_end:
        put(a, 0x168, len(a))
        table = len(a)
        a.extend(bytes(8 * 4))
        for i in range(8):
            put(a, table + 4 * i, move(26, i))
    return bytes(a), len(remap)


def normal_entries(k):
    if k == "3B":
        return {7: 7, 8: 6, 9: 3, 10: 6, 11: 3}
    if k == "44":
        return {7: 13}
    return {10: 30}


def animation_counts(k):
    common = {
        0: 8,
        1: 12,
        2: 4,
        3: 3,
        4: 2,
        5: 8,
        6: 3,
        13: 35,
        16: 22,
        17: 4,
        18: 1,
        24: 5,
    }
    if k in ("3C", "3D", "3E", "3F", "40", "41", "43"):
        common[26] = 8
    return common | normal_entries(k)


def validate_anim(k, s):
    a = s[5]
    sprites = u32(s[1], 0) // 4
    nbox = len(s[6]) // 16
    roots = struct.unpack_from("<27I", a, 256)
    require(
        all(
            (
                off >= 0x16C
                and off + 4 <= len(a)
                and (not off % 4)
                or (off == 0 and k == "3B" and (g == 26))
                for g, off in enumerate(roots)
            )
        ),
        "expected all((off >= 0x16C and off + 4 <= len(a) and (not off % 4) or (off == 0 and k == '3B' and (g == 26)) for g, off in enumerate(roots)))",
    )
    normal = normal_entries(k)
    counts = animation_counts(k)
    visited = 0
    attacks = 0
    frames = 0
    normalmap = {}
    for group, total in counts.items():
        for i in range(total):
            at, rows = seq(a, group, i)
            require(
                at >= 0x16C and rows and (not at % 4), (k, group, i, "unresolved", at)
            )
            end = u32(a, at + len(rows) * 20)
            require(
                0x16C <= end <= len(a) - 20 and (not end % 4), (k, group, i, "end", end)
            )
            require(any((row[2] for row in rows)), (k, group, i, "zero time"))
            hit = set()
            for row in rows + [a[end : end + 20]]:
                sprite = u32(row, 4)
                box = u16(row, 18)
                require(
                    sprite == 0xFFFFFFFF or sprite < sprites,
                    (k, group, i, "sprite", sprite, sprites),
                )
                require(box < nbox, (k, group, i, "box", box, nbox))
                frames += 1
                if group in normal and row[0] & 127:
                    ident = row[0] & 127
                    dam = s[8][ident * 28]
                    if dam and (u16(s[6], box * 16) or u16(s[6], box * 16 + 2)):
                        hit.add((ident, dam))
            visited += 1
            if group in normal:
                require(hit, (k, group, i, "no active attacks"))
                attacks += 1
                normalmap[f"{group}/{i}"] = sorted(hit)
    return dict(
        routes=visited,
        checked_frames=frames,
        normals=attacks,
        normal_ids_power=normalmap,
    )


def validate_boxes(s):
    require(
        len(s[6]) % 16 == 0 and len(s[7]) % 8 == 0 and (len(s[8]) == 3584),
        "expected len(s[6]) % 16 == 0 and len(s[7]) % 8 == 0 and (len(s[8]) == 3584)",
    )
    for i in range(0, len(s[6]), 16):
        for j, raw in enumerate(struct.unpack_from("<7H", s[6], i)):
            require(raw & 0x1FFF < len(s[7]) // 8, (i // 16, j, raw, len(s[7]) // 8))
    require(len(s[7]) >= 255 * 8, "expected len(s[7]) >= 255 * 8")


def validate_gfx(s, codec):
    cells, spr = s[:2]
    ns = u32(spr, 0) // 4
    nc = u32(cells, 0) // 4
    require(
        nc and ns and (nc * 4 <= len(cells)) and (ns * 4 <= len(spr)),
        "expected nc and ns and (nc * 4 <= len(cells)) and (ns * 4 <= len(spr))",
    )
    parts = 0
    dims = []
    storage = []
    tiles = []
    for pid in range(nc):
        at = u32(cells, pid * 4)
        require(
            at >= 4 * nc and at + 4 <= len(cells),
            "expected at >= 4 * nc and at + 4 <= len(cells)",
        )
        w, h = cells[at + 2] * 8, cells[at + 3] * 8
        require(
            0 < cells[at] * 8 <= w and 0 < cells[at + 1] * 8 <= h,
            "expected 0 < cells[at] * 8 <= w and 0 < cells[at + 1] * 8 <= h",
        )
        last = u32(cells, pid * 4 + 4) if pid < nc - 1 else len(cells)
        packed = cells[at + 4 : last]
        decoded, used = codec.decode_lzss(packed, w * h // 2)
        require(
            len(decoded) == w * h // 2 and used <= len(packed),
            "expected len(decoded) == w * h // 2 and used <= len(packed)",
        )
        dims.append((w, h))
    for sid in range(ns):
        at = u32(spr, sid * 4)
        require(
            at >= 4 * ns and at + 2 <= len(spr),
            "expected at >= 4 * ns and at + 2 <= len(spr)",
        )
        count = u16(spr, at)
        require(
            at + 2 + 8 * count <= len(spr), "expected at + 2 + 8 * count <= len(spr)"
        )
        budget = 0
        needed = 0
        for i in range(count):
            flags, pid = struct.unpack_from("<HH", spr, at + 6 + 8 * i)
            require(
                pid < nc and flags & 1008 <= 112,
                "expected pid < nc and flags & 1008 <= 112",
            )
            w, h = dims[pid]
            step = min(w, h, 32)
            require(
                step in (8, 16, 32) and (not w % step) and (not h % step),
                "expected step in (8, 16, 32) and (not w % step) and (not h % step)",
            )
            budget += w * h // 2
            needed += (w // step) * (h // step)
            parts += 1
        require(
            budget <= 131072 and needed <= 384,
            "expected budget <= 131072 and needed <= 384",
        )
        storage.append(budget)
        tiles.append(needed)
    return dict(
        cells=nc,
        sprites=ns,
        sprite_parts=parts,
        max_decoded=max(storage),
        max_tiles=max(tiles),
    )


def pack(k, d, gfx, snk, cpu4, codec):
    h = struct.unpack_from("<16I", d)
    require(
        h[0] == 64 and h[4] == h[14] == h[15] == 0,
        "expected h[0] == 64 and h[4] == h[14] == h[15] == 0",
    )
    require((not h[1]) == (k == "3E"), "expected (not h[1]) == (k == '3E')")
    require(
        d[h[13] : h[13] + len(cpu4)] == cpu4,
        "expected d[h[13]:h[13] + len(cpu4)] == cpu4",
    )
    parts = [d[h[i] : h[i + 1]] for i in range(13)] + [cpu4]
    if k == "3E":
        parts[0] = d[h[0] : h[2]]
        parts[1] = gfx
        parts[5] = snk
        relocated = 0
    else:
        parts[5], relocated = rebase_anim(d[h[5] :], h[6] - h[5])
    # fighter_grip in pl_dm.c accesses a single 128-entry path for any
    # guest. Kyo/Iori have unrelated placement code after their grips.
    require(h[5] >= h[3] + 1024, "short grip table")
    parts[3] = d[h[3] : h[3] + 1024]
    parts[4] = b""
    require(
        len(parts[2]) >= 1824
        and len({parts[2][i * 256 : i * 256 + 32] for i in range(6)}) == 6,
        "expected len(parts[2]) >= 1824 and len({parts[2][i * 256:i * 256 + 32] for i in range(6)}) == 6",
    )
    require(
        [len(p) for p in parts[9:]] == [704, 1152, 1984, 3136, 2592],
        "expected [len(p) for p in parts[9:]] == [704, 1152, 1984, 3136, 2592]",
    )
    info = validate_gfx(parts, codec)
    validate_boxes(parts)
    info.update(validate_anim(k, parts))
    out = bytearray(64)
    for i, p in enumerate(parts):
        if not p:
            continue
        require(
            not len(out) % 4 and (not len(p) % 4),
            "expected not len(out) % 4 and (not len(p) % 4)",
        )
        put(out, 4 * i, len(out))
        out.extend(p)
    require(len(out) <= CAP, "expected len(out) <= CAP")
    offsets = struct.unpack_from("<14I", out)
    info.update(
        source_id=k,
        source_sha256=sha(d),
        bytes=len(out),
        sha256=sha(out),
        crc32=f"{zlib.crc32(out):08x}",
        offsets=offsets,
        part_lengths=[len(p) for p in parts],
        relocated_presentations=relocated,
    )
    return bytes(out), info
