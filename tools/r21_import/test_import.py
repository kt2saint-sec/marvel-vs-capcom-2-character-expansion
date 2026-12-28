"""Fast contract tests. No game, source tree, artwork or emulator required."""

import json
import struct
import unittest
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

from .handoff import validate
from .mechanics import deployed_tag
from .pack import seq, validate_boxes
from .source import GUESTS, verify
from .throw_audit import REFERENCES, audit_throws, compare_poses
from .verify import cases


class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(
            Path(__file__).with_name("controls.example.json").read_text()
        )

    def check(self):
        return validate(json.dumps(self.data).encode())

    def test_normalize(self):
        result = self.check()
        self.assertIsNone(result["native_id"])
        self.assertFalse(result["gameplay_verified"])
        down, diagonal, super_move = result["commands"]
        self.assertEqual(down["state"], diagonal["state"])
        self.assertEqual(diagonal["lever_words"], [0x1800])
        self.assertEqual(super_move["lever_words"], [0x1000, 0x1800, 0x800])
        self.assertEqual(super_move["button_mask"], 0x300)
        self.assertTrue(super_move["require_all"])

    def test_no_rebinding(self):
        for key in [*GUESTS, "onslaught", "ultra_rugal", "../file", ""]:
            self.data["fighter"] = key
            with self.assertRaises(ValueError):
                self.check()

    def test_no_binary_or_asset_fields(self):
        for value in [bytes(64), b"{}", b'{"x":1,"x":2}', bytes(65537)]:
            with self.assertRaises(ValueError):
                validate(value)
        self.data["art"] = "external"
        with self.assertRaises(ValueError):
            self.check()

    def test_ambiguity(self):
        self.data["commands"].append(dict(self.data["commands"][0], state=99))
        with self.assertRaises(ValueError):
            self.check()

    def test_bad_command(self):
        for field, value in [
            ("state", True),
            ("state", -1),
            ("bars", 6),
            ("motion", "0"),
            ("buttons", "MP"),
            ("stance", "any"),
            ("buttons", []),
        ]:
            with self.subTest(field=field):
                old = self.data["commands"][0][field]
                self.data["commands"][0][field] = value
                with self.assertRaises(ValueError):
                    self.check()
                self.data["commands"][0][field] = old


class ThrowAuditTest(unittest.TestCase):
    def test_pinned_references(self):
        self.assertEqual(set(REFERENCES), set(GUESTS) - {"zero"})
        self.assertEqual(REFERENCES["rock"], ((10, 23), (10, 4), (10, 23)))

    def test_pose_timing(self):
        self.assertTrue(compare_poses([3, 3, 5, 3], [3, 5, 5, 3], False))
        with self.assertRaisesRegex(ValueError, "pose order"):
            compare_poses([3, 5, 5], [3, 5, 3], False)

    def test_uniform_sampling(self):
        self.assertFalse(compare_poses([2, 7, 4], [2, 7, 3, 4], True))
        with self.assertRaisesRegex(ValueError, "sampling"):
            compare_poses([2, 3, 4], [2, 7, 3, 4], True)

    def test_zero_back_triplet(self):
        anim = bytearray(0x240)
        struct.pack_into("<I", anim, 0x100 + 20 * 4, 0x16C)
        for i in range(6):
            offset = 0x188 + i * 20
            struct.pack_into("<I", anim, 0x16C + 4 * i, offset)
            anim[offset + 3] = 0x80
        binding = dict(group=20, sequences=[0, 1, 2])
        rows = audit_throws("zero", binding, anim)
        self.assertEqual([r["sequence"] for r in rows if r["direction"] == "back"], [3, 4, 5])
        anim[offset + 3] = 0
        with self.assertRaisesRegex(ValueError, "unterminated"):
            audit_throws("zero", binding, anim)


class GuardTest(unittest.TestCase):
    def test_wrong_revision(self):
        with self.assertRaisesRegex(ValueError, "Track 3"):
            verify(BytesIO(b"wrong"))

    def test_no_default_slot(self):
        self.assertEqual(len(set(v[1] for v in GUESTS.values())), 9)
        self.assertNotIn("42", {v[0] for v in GUESTS.values()})
        self.assertNotEqual(GUESTS["kyo"][1], int(GUESTS["kyo"][0], 16))

    def test_unterminated_sequence(self):
        anim = bytearray(0x1A0)
        struct.pack_into("<I", anim, 0x100, 0x16C)
        struct.pack_into("<I", anim, 0x16C, 0x170)
        with self.assertRaisesRegex(ValueError, "unterminated"):
            seq(anim, 0, 0)

    def test_bad_hurt_box(self):
        data = [None] * 6 + [bytearray(16), bytes(255 * 8), bytes(3584)]
        validate_boxes(data)
        struct.pack_into("<H", data[6], 4, 255)
        with self.assertRaises(ValueError):
            validate_boxes(data)

    def test_reject_wrong_team_id(self):
        with self.assertRaisesRegex(ValueError, "wrong tag slot"):
            deployed_tag(SimpleNamespace(), "41", [bytes(0x8000)], b"", b"")

    def test_stagger_order(self):
        samples = {
            name: pad
            for name, air, pad in cases([3, 0x9100, 0, 0, 4096, 6144, 2048, 768])
        }
        self.assertEqual(samples["stagger_256"][-2:], [0x900, 0xB00])
        self.assertEqual(samples["stagger_512"][-2:], [0xA00, 0xB00])


if __name__ == "__main__":
    unittest.main()
