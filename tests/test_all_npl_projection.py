"""Synthetic regression for an entirely nonperforming projected book."""

from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase

from basel.engine import Capital, Exposure, calculate, planning_limits
from basel.planning import load_config, project

ROOT = Path(__file__).resolve().parents[1]


class AllNplProjectionTests(TestCase):
    def test_exhausted_performing_book_keeps_npl_and_other_rwa(self):
        capital = Capital(*(D(n) for n in (80, 90, 100, 0, 0, 50, 0)))
        limits = planning_limits(D(".115"), 1)
        config = load_config(ROOT / "data/planning-scenarios.json")
        config["scenarios"]["severe"].update(
            new_npl_pct=[100, 0, 0],
            cure_pct=[0, 50, 0],
            writeoff_pct=[0, 0, 0],
            npl_coverage_pct=[60, 60, 60],
            pre_provision_margin_pct=[0, 0, 0],
        )
        opening = [Exposure("S", "O", "sme", 100)]
        first, second, _ = project(opening, capital, limits, config, "severe", 0)
        self.assertEqual(first["closing_drawn_vnd"], 100)
        self.assertEqual(first["performing_vnd"], 0)
        self.assertEqual(first["closing_npl_vnd"], 100)
        self.assertEqual(first["npl_provision_vnd"], 60)
        self.assertEqual(first["performing_rwa_vnd"], 0)
        self.assertEqual(first["npl_rwa_vnd"], 60)
        self.assertEqual(first["total_rwa_vnd"], 110)
        self.assertEqual(first["car_capital_vnd"], 40)
        self.assertEqual(second["performing_vnd"], 50)
        self.assertEqual(second["cures_vnd"], 50)
        self.assertEqual(second["closing_npl_vnd"], 50)
        self.assertEqual(second["performing_rwa_vnd"], D("42.5"))
        self.assertEqual(second["npl_rwa_vnd"], 30)
        self.assertEqual(second["total_rwa_vnd"], D("122.5"))

    def test_empty_opening_snapshot_is_still_an_error(self):
        with self.assertRaisesRegex(ValueError, "snapshot"):
            calculate([])
