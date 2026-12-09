import unittest
from copy import deepcopy
from decimal import Decimal as D
from pathlib import Path

from basel.__main__ import load_capital
from basel.engine import calculate, planning_limits
from basel.planning import Loan, build_plan, fund, income_statement, load_config, project, test_limits
from basel.study import demo_snapshots, summarize

ROOT = Path(__file__).resolve().parents[1]


class CapitalPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.book = demo_snapshots()
        _, cls.capital, config = load_capital(ROOT / "data/capital.json")
        cls.limits = planning_limits(D(config["internal_car_pct"]) / 100, config["adoption_year"])
        cls.snapshot = summarize(calculate(cls.book), cls.capital)
        cls.config = load_config(ROOT / "data/planning-scenarios.json")
        cls.plan = build_plan(cls.book, cls.capital, cls.snapshot, cls.limits, cls.config)

    def test_hand_calculation_and_provision_sensitivity(self):
        income = income_statement(60, 80, 0, D(50), D(".2"), D(".25"))
        self.assertEqual(income["provision_expense_vnd"], 20)
        self.assertEqual(income["retained_earnings_vnd"], 18)
        self.assertEqual(D(".115") * 1200 - (110 + income["retained_earnings_vnd"]), 10)
        fixed = income_statement(60, 80, 0, D(50), D(".2"), D(0))
        stressed = income_statement(60, 85, 0, D(50), D(".2"), D(0))
        self.assertLess(stressed["retained_earnings_vnd"], fixed["retained_earnings_vnd"])
        loss = income_statement(60, 80, 12, D(25), D(".2"), D(".25"))
        self.assertEqual(loss["dividends_vnd"], 0)
        self.assertEqual(loss["retained_earnings_vnd"], -7)

    def test_three_year_rollforwards(self):
        opening = self.plan["opening"]
        self.assertEqual(opening["total_rwa_vnd"], self.snapshot["total_rwa"])
        for key in self.limits:
            self.assertEqual(opening[f"{key}_capital_vnd"], self.snapshot["capital"][key])
            self.assertEqual(opening[f"{key}_pct"], self.snapshot["ratios"][key] * 100)
        for choices in self.plan["choices"].values():
            self.assertEqual(len(choices), 31)
            for choice in choices.values():
                for rows in (choice["years"], choice["funded"]):
                    previous = opening
                    for row in rows:
                        self.assertEqual(row["opening_drawn_vnd"], previous["closing_drawn_vnd"])
                        self.assertEqual(row["opening_npl_vnd"], previous["closing_npl_vnd"])
                        self.assertEqual(row["opening_provision_vnd"], previous["closing_provision_vnd"])
                        self.assertEqual(row["total_rwa_vnd"], row["performing_rwa_vnd"] +
                                         row["npl_rwa_vnd"] + row["other_rwa_vnd"])
                        for key in self.limits:
                            self.assertEqual(row[f"opening_{key}_capital_vnd"], previous[f"{key}_capital_vnd"])
                            expected = (row[f"opening_{key}_capital_vnd"] + row["retained_earnings_vnd"] +
                                        row["equity_issued_vnd"])
                            self.assertAlmostEqual(row[f"{key}_capital_vnd"], expected, places=12)
                        previous = row

    def test_decisions_against_full_trajectories(self):
        adverse = self.plan["choices"]["adverse"]
        choice = adverse[15]
        self.assertEqual(choice["first_car_breach"], 2)
        self.assertEqual((choice["binding_year"], choice["binding_ratio"]), (3, "car"))
        self.assertEqual(choice["maximum_growth_pct"], 11)
        args = (self.book, self.capital, self.limits, self.config, "adverse")
        unfinanced = project(*args, 15)
        self.assertEqual(test_limits(unfinanced, self.limits), choice["years"])
        equity = choice["equity_vnd"]
        self.assertEqual(fund(unfinanced, self.limits, equity), choice["funded"])
        self.assertTrue(any(row["breached_limits"] for row in fund(unfinanced, self.limits, equity - 1)))
        self.assertFalse(any(row["breached_limits"] for row in test_limits(project(*args, 11), self.limits)))
        self.assertTrue(any(row["breached_limits"] for row in test_limits(project(*args, 12), self.limits)))
        self.assertIsNone(self.plan["choices"]["severe"][15]["maximum_growth_pct"])
        self.assertEqual(self.plan["choices"]["base"][15]["maximum_growth_pct"], 30)

    def test_depletion_stops_visible_series_but_equity_can_restore_it(self):
        config = deepcopy(self.config)
        config["scenarios"]["severe"]["new_npl_pct"] = [50, 50, 50]
        raw = project(self.book, self.capital, self.limits, config, "severe", 0)
        visible = test_limits(raw, self.limits)
        self.assertTrue(visible[-1]["cet1_exhausted"])
        self.assertLess(len(visible), 3)
        self.assertEqual(len(raw), 3)
