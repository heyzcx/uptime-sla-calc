#!/usr/bin/env python3
"""Tests for uptime_sla. Run: python3 -m unittest -v"""
import unittest

from uptime_sla import (downtime_budget, format_duration, parse_duration,
                        uptime_from_downtime)


class ParseDurationTest(unittest.TestCase):
    def test_units_and_combos(self):
        self.assertEqual(parse_duration("90s"), 90)
        self.assertEqual(parse_duration("43m"), 2580)
        self.assertEqual(parse_duration("1h30m"), 5400)
        self.assertEqual(parse_duration("2d4h"), 187200)
        self.assertEqual(parse_duration("1.5h"), 5400)

    def test_rejects_garbage(self):
        for bad in ("", "abc", "10x", "h30", "1h foo"):
            with self.assertRaises(ValueError):
                parse_duration(bad)


class BudgetTest(unittest.TestCase):
    def test_known_values(self):
        # 99.9% ("three nines") is famously ~43m of downtime a month.
        self.assertAlmostEqual(downtime_budget(99.9, "month"), 2629.7, delta=1)
        # 99% allows 1% of a day = 14.4 minutes.
        self.assertAlmostEqual(downtime_budget(99, "day"), 864, delta=0.01)
        self.assertEqual(downtime_budget(100, "year"), 0)

    def test_rejects_out_of_range(self):
        for bad in (0, -1, 100.1):
            with self.assertRaises(ValueError):
                downtime_budget(bad, "month")


class UptimeTest(unittest.TestCase):
    def test_round_trip(self):
        budget = downtime_budget(99.95, "month")
        self.assertAlmostEqual(uptime_from_downtime(budget, "month"), 99.95, places=6)

    def test_no_downtime_is_100(self):
        self.assertEqual(uptime_from_downtime(0, "year"), 100)


class FormatTest(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_duration(45), "45s")
        self.assertEqual(format_duration(2629.7), "43m 50s")
        self.assertEqual(format_duration(90061), "1d 1h 1m")


if __name__ == "__main__":
    unittest.main()
