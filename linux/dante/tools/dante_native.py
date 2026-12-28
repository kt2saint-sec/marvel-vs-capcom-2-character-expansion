"""Bind compiled Dante sprites to the local Integration action sequences.

The caller supplies the existing Dante sections, a PoseSet with compiled
sprite IDs, host walk tracks and the C index. Returns new sections 5, 6 and 7
without changing the input buffers. No image data or other roster dependency.
"""

import struct


def bind_native(sections, p, host, index):
    anim = bytearray(sections[5])

    def u(a):
        return struct.unpack_from("<I", anim, a)[0]

    def entry(g, i):
        return u(256 + 4 * g) + 4 * i

    def rows(g, i):
        s = u(entry(g, i))
        if s < 364:
            raise ValueError("missing route")
        while True:
            row = bytearray(anim[s : s + 20])
            if len(row) != 20 or row[2] == 0:
                raise ValueError("truncated animation row")
            yield row
            if row[3] & 128:
                break
            s += 20

    def emit(g, i, seq, loop=-1):
        start = len(anim)
        struct.pack_into("<I", anim, entry(g, i), start)
        for k, (row, sid, dt) in enumerate(seq):
            if not 0 <= sid < len(p.frames) or not 1 <= dt <= 127:
                raise ValueError("invalid frame")
            row = bytearray(row)
            row[2], row[3] = dt, 128 if k + 1 == len(seq) else 0
            struct.pack_into("<I", row, 4, sid)
            anim.extend(row)
        anim.extend(struct.pack("<I", start + 20 * (loop % len(seq))))

    def rebind(g, i, ids):
        old = [r for r in rows(g, i) for _ in range(r[2])]
        if len(old) != len(ids):
            raise ValueError((g, i, len(old), len(ids)))
        emit(g, i, [(r, v, 1) for r, v in zip(old, ids)])
        assert [(r[:2], r[8:]) for r in rows(g, i)] == [(r[:2], r[8:]) for r in old]

    if set(p.timelines) != set(range(86)) - {0, 65, 73, 74, 75, 76, 79}:
        raise ValueError("incomplete timelines")
    for i, ids in p.timelines.items():
        rebind(7, i, ids)
    for g, i, k in [
        (18, 0, 80),
        (19, 0, 81),
        (26, 7, 72),
        (26, 0, 77),
        (26, 1, 78),
        (25, 0, 54),
        (25, 1, 41),
        (25, 2, 32),
        (2, 0, 23),
        (2, 1, 24),
    ]:
        struct.pack_into("<I", anim, entry(g, i), u(entry(7, k)))
    for i, name in enumerate(["walk_forward", "walk_back"], 2):
        base = list(rows(0, i))
        emit(
            0,
            i,
            [
                (base[j % len(base)], p.index[key][0], end - start)
                for j, (start, end, key) in enumerate(host["tracks"][name]["spans"])
            ],
            0,
        )
    tag = list(rows(22, 0))
    emit(22, 0, [(tag[0], p.timelines[82][6], 120), (tag[1], p.timelines[82][15], 1)])
    # Reserve valid spare group 8 entries for the install stance and sustained flight.
    base = next(rows(0, 0))
    for i, keys in enumerate((("d1", "d2", "d3", "d4", "d3", "d2"), ("d7", "d8"))):
        emit(8, i, [(base, p.index[key][0], 6) for key in keys], 0)
    # Update six illustrated routes from the C table. Keep the victim boxes,
    # attack ids, durations and every unrelated pattern byte intact.
    patterns = bytearray(sections[6])
    rect = bytearray(sections[7])

    def intern(buf, s):
        for j in range(0, len(buf), len(s)):
            if buf[j : j + len(s)] == s:
                return j // len(s)
        buf.extend(s)
        return len(buf) // len(s) - 1

    for action in [33, 34, 37, 39, 43, 69]:
        route = u(entry(7, action))
        for span in index["moves"][action]["spans"]:
            if not span[3]:
                continue
            left, b, r, t = span[11]
            j = intern(
                rect,
                struct.pack(
                    "<4h",
                    -(left + r) // 2,
                    (r - left + 1) // 2,
                    -(b + t) // 2,
                    (t - b + 1) // 2,
                ),
            )
            if not (256 <= j < 8192 or 0 < j < 252):
                raise ValueError("reserved box")
            for k in range(span[0], span[1]):
                off = route + 20 * k
                if not anim[off] or anim[off + 2] != 1:
                    raise ValueError("contact mismatch")
                previous = 16 * struct.unpack_from("<H", anim, off + 18)[0]
                pat = struct.pack("<H", j) + patterns[previous + 2 : previous + 16]
                struct.pack_into("<H", anim, off + 18, intern(patterns, pat))
    return anim, patterns, rect
