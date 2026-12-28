"""Synthetic failures for the numeric checks in the Linux match replay."""
import unittest

from .post_tag import CASES, DAMAGE, check


class MatchCheck(unittest.TestCase):
    def setUp(self):
        # Fictional fixture with one tag, a projectile and a four-hit super.
        self.name = "rock"
        _, _, tag, special, hyper = CASES[self.name]
        self.rows = {}
        for t in (119, *range(140, 156), 225, 309, 310, 425, 509, 510, 929):
            self.rows[t] = dict(active=True, action=0, animation=(0, 0, 0), enemy=0,
                                hp=144 - tag * (t >= 148) - 8 * (t >= 425) - 40 * (t >= 929),
                                bars=3 - int(t >= 510))
        self.rows[225]["enemy"] = 17
        self.rows[310].update(action=21, animation=special)
        self.rows[510].update(action=29, animation=hyper)

    def test_tag_landing(self):
        self.assertEqual(set(CASES), set(DAMAGE))
        self.assertEqual(check(self.name, self.rows)["tag_tick"], 148)

    def test_double_entry(self):
        self.rows[147]["hp"] -= 1
        with self.assertRaisesRegex(AssertionError, "tag contact"):
            check(self.name, self.rows)

    def test_incomplete_super(self):
        self.rows[929]["hp"] += 20
        with self.assertRaisesRegex(AssertionError, "damage"):
            check(self.name, self.rows)

    def test_punch_fallback(self):
        self.rows[310]["action"] = 20
        with self.assertRaisesRegex(AssertionError, "wrong move"):
            check(self.name, self.rows)

    def test_unpaid_super(self):
        self.rows[929]["bars"] = 3
        with self.assertRaisesRegex(AssertionError, "bars"):
            check(self.name, self.rows)

    def test_stuck_opponent(self):
        self.rows[929]["enemy"] = 31
        with self.assertRaisesRegex(AssertionError, "recovery"):
            check(self.name, self.rows)
