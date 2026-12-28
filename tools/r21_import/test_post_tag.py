"""Synthetic failures for the numeric checks in the Linux match replay."""
import unittest

from .post_tag import CASES, DAMAGE, check, check_geese, check_sweep, check_wind


class WindCheck(unittest.TestCase):
    def test_both_winds(self):
        check_wind([(16, 18), (17, 26)], True, 183)
        check_wind([(71, 64)], False, 318)

    def test_no_invisible_or_mismatched_wind(self):
        for layers, small in (([], True), ([(17, 26)], True), ([], False), ([(71, 18)], False)):
            with self.subTest(layers=layers, small=small):
                with self.assertRaisesRegex(AssertionError, "wind layer"):
                    check_wind(layers, small, 183)


class GeeseCheck(unittest.TestCase):
    def setUp(self):
        self.rows = {t: dict(frozen=510 <= t <= 546, received=66, hp=122 - 11 * (t >= 548))
                     for t in range(509, 561)}
        self.rows[146] = dict(reaction=10)
        self.rows[180] = dict(height=516)

    def test_launch_and_storm(self):
        check_geese(self.rows, 146)

    def test_sweep_pickup(self):
        hits = [105, 179, 194, 208, 222, 237]
        rows = {t: dict(hp=144 - sum(loss for hit, loss in zip(hits, (14, 11, 11, 10, 10, 9))
                                    if t >= hit), received=12 if t < 179 else 66,
                        combo=sum(t >= h for h in hits), bars=3 if t < 142 else 2)
                for t in [*range(99, 250), 354]}
        rows[140]["animation"] = CASES["geese"][4]
        rows[178].update(stance=3, height=0)
        rows[179].update(reaction=0, height=0)
        rows[354].update(action=0, enemy=0, active=True)
        check_sweep(rows, 23, 140)
        rows[179]["reaction"] = 24
        with self.assertRaisesRegex(AssertionError, "ground pickup"):
            check_sweep(rows, 23, 140)
        rows[208]["combo"] = 1
        with self.assertRaisesRegex(AssertionError, "broken sweep"):
            check_sweep(rows, 23, 140)

    def test_grounded_kick(self):
        self.rows[146]["reaction"] = 0
        with self.assertRaisesRegex(AssertionError, "did not launch"):
            check_geese(self.rows, 146)

    def test_extra_windup(self):
        self.rows[548]["hp"] = 122
        with self.assertRaisesRegex(AssertionError, "startup"):
            check_geese(self.rows, 146)


class MatchCheck(unittest.TestCase):
    def setUp(self):
        # One tag, a projectile and five release events on Rock's storm.
        self.name = "rock"
        _, _, tag, special, hyper = CASES[self.name]
        self.rows = {}
        hits = (550, 567, 585, 602, 620)
        for t in (119, *range(140, 156), 225, 309, 310, 425, 509, *range(510, 683), 929):
            self.rows[t] = dict(active=True, action=0, animation=(0, 0, 0), enemy=0,
                                hp=144 - tag * (t >= 148) - 8 * (t >= 425) -
                                sum(loss for hit, loss in zip(hits, (10, 10, 10, 9, 9)) if t >= hit),
                                bars=3 - int(t >= 510), partial=10)
        self.rows[225]["enemy"] = 17
        self.rows[310].update(action=21, animation=special)
        self.rows[510].update(action=29, animation=hyper)
        self.rows[550].update(action=29, animation=(6, 18, 53))
        self.rows[635].update(action=29, animation=(6, 18, 56))
        for t in hits:
            self.rows[t].update(received=80, reaction=0, enemy=32)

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

    def test_delayed_fifth_pulse_with_same_total(self):
        self.rows[620]["hp"] += 9
        with self.assertRaisesRegex(AssertionError, "at 620"):
            check(self.name, self.rows)

    def test_double_flash_pause(self):
        self.rows[550]["animation"] = (6, 18, 50)
        with self.assertRaisesRegex(AssertionError, "super phase"):
            check(self.name, self.rows)

    def test_wrong_super_recovery(self):
        self.rows[635]["animation"] = (6, 18, 53)
        with self.assertRaisesRegex(AssertionError, "super phase"):
            check(self.name, self.rows)

    def test_partial_meter_refund(self):
        self.rows[929]["partial"] += 1
        with self.assertRaisesRegex(AssertionError, "refund"):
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
