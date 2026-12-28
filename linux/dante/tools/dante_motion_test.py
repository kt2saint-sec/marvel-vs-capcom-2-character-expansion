"""Asset-free checks of the private binder and control-based timing."""

import json
from pathlib import Path
from types import SimpleNamespace
import struct
import unittest
from dante_motion import track
from dante_native import bind_native

MOVES = json.loads(
    (Path(__file__).resolve().parents[1] / "dante-index.json").read_text()
)["moves"]


class MotionTests(unittest.TestCase):
    def test_coverage(self):
        old = {28, 41, 54, 64}
        for m in MOVES[25:72]:
            if m["id"] in old or m["id"] == 65:
                continue
            seq = track(m)
            self.assertEqual(len(seq), m["end"], m["name"])
            self.assertTrue(all(seq))
            for i in range(m["hits"]):
                t = m["startup"] + i * m["period"]
                self.assertEqual(len(set(seq[t : t + m["active"]])), 1, m["name"])
        seq = track(MOVES[71])
        self.assertEqual([seq[t] for t in range(10, 71, 6)], ["s4"] * 10 + ["s8"])
        self.assertEqual(seq[69:71], ["s7", "s8"])
        self.assertEqual(seq[-1], "ready")

    def test_bind(self):
        # Synthetic native groups. No existing character data or private art.
        a = bytearray(364 + 27 * 86 * 4)

        def put(at, v):
            struct.pack_into("<I", a, at, v)

        def slot(g, n):
            return 364 + (g * 86 + n) * 4

        ids = set(range(86)) - {0, 65, 73, 74, 75, 76, 79}
        for g in range(27):
            put(256 + 4 * g, slot(g, 0))

        def write(g, n, sequence):
            put(slot(g, n), len(a))
            for k, (hit, dt) in enumerate(sequence):
                a.extend(
                    struct.pack(
                        "<4B16x", hit, 0, dt, 128 if k == len(sequence) - 1 else 0
                    )
                )

        for n in ids:
            m = MOVES[n]
            write(7, n, [(r[3], r[1] - r[0]) for r in m["spans"]])
        for n in [0, 2, 3]:
            write(0, n, [(0, 3)])
        write(22, 0, [(82, 120), (0, 1)])
        secs = {5: bytes(a), 6: bytes(16), 7: bytes(2048)}
        idx = {k: [i] for i, k in enumerate("d1 d2 d3 d4 d7 d8 walk".split())}
        p = SimpleNamespace(
            index=idx,
            frames=range(500),
            timelines={n: [n] * MOVES[n]["end"] for n in ids},
        )
        host = {
            "tracks": {
                k: {"spans": [[0, 4, "walk"]]} for k in ["walk_forward", "walk_back"]
            }
        }

        def build():
            return bind_native(secs, p, host, {"moves": MOVES})

        anim, patterns, rects = build()
        self.assertEqual(secs[5], bytes(a))
        self.assertEqual(build(), (anim, patterns, rects))

        def at(g, n):
            return struct.unpack_from("<I", anim, slot(g, n))[0]

        self.assertEqual(at(26, 7), at(7, 72))
        self.assertEqual(at(25, 0), at(7, 54))
        self.assertEqual(at(26, 1), at(7, 78))
        for n in ids:
            start = at(7, n)
            for t in range(MOVES[n]["end"]):
                off = start + t * 20
                self.assertEqual(anim[off + 2], 1)
                self.assertEqual(struct.unpack_from("<I", anim, off + 4)[0], n)
                self.assertEqual(bool(anim[off + 3] & 128), t == MOVES[n]["end"] - 1)
                if n in [33, 34, 37, 39, 43, 69] and anim[off]:
                    pat = struct.unpack_from("<H", anim, off + 18)[0]
                    box = struct.unpack_from("<H", patterns, pat * 16)[0]
                    self.assertGreaterEqual(box, 256)
                    self.assertLess(box * 8, len(rects))
                    if n == 37:
                        self.assertGreater(
                            struct.unpack_from("<h", rects, box * 8 + 4)[0], 0
                        )
        p.timelines[71].pop()
        with self.assertRaises(ValueError):
            build()
        del p.timelines[71]
        with self.assertRaises(ValueError):
            build()


if __name__ == "__main__":
    unittest.main()
