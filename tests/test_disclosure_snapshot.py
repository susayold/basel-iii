"""Guard the complete annual comparison and preserve source exceptions."""
import csv
import unittest

from scripts.analyze_car import annual_attribution, compare
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data/bank-disclosures.csv"


class DisclosureSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with DATA.open(encoding="utf-8-sig", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))
        cls.index = {
            (row["bank"], row["scope"], row["framework"], row["period"]): row
            for row in cls.rows
        }

    def test_five_complete_year_ends_for_core_panel(self):
        self.assertEqual(len(self.index), len(self.rows))
        for bank in ("VPBank", "Techcombank", "VIB", "VietinBank"):
            for scope in ("consolidated", "separate"):
                for year in range(2021, 2026):
                    identity = (bank, scope, "TT41", f"{year}-12-31")
                    with self.subTest(identity=identity):
                        row = self.index[identity]
                        for field in ("own_funds", "total_rwa", "credit_rwa", "counterparty_rwa",
                                      "operational_rwa", "market_rwa"):
                            self.assertGreater(Decimal(row[f"{field}_vnd_bn"]), 0)
                        self.assertRegex(row["source_sha256"], r"^[0-9a-f]{64}$")
                        self.assertRegex(row["source_url"], r"^https://")
                        self.assertTrue(row["source_pdf_pages"])

    def test_attribution_reconciles_and_uses_period_disclosures(self):
        output = annual_attribution(self.rows)
        self.assertEqual(len(output), 40)
        changes = {"Techcombank": -43, "VIB": -36, "VPBank": 8, "VietinBank": 75}
        for item in output:
            with self.subTest(bank=item["bank"], start=item["start"], end=item["end"], scope=item["scope"]):
                before = self.index[(item["bank"], item["scope"], "TT41", item["start"])]
                after = self.index[(item["bank"], item["scope"], "TT41", item["end"])]
                raw_delta = sum(
                    sign * Decimal(point["own_funds_vnd_bn"]) / Decimal(point["total_rwa_vnd_bn"]) * 10000
                    for sign, point in ((1, after), (-1, before))
                )
                self.assertAlmostEqual(item["net_recalculated_bp"], raw_delta, places=18)
                self.assertEqual(item["capital_effect_bp"] + item["rwa_effect_bp"], item["net_recalculated_bp"])
                if item["scope"] == "consolidated" and item["window"] == "full":
                    self.assertEqual(item["net_published_bp"], changes[item["bank"]])
        latest_ctg = self.index[("VietinBank", "consolidated", "TT41", "2025-12-31")]
        self.assertEqual(latest_ctg["published_car_pct"], "9.89")
        self.assertEqual(latest_ctg["check"], "matched_derived")
        self.assertEqual(latest_ctg["source_pdf_pages"], "4")

    def test_attribution_keeps_ratio_only_when_inputs_are_missing(self):
        before = self.index[("VietinBank", "separate", "TT41", "2024-12-31")]
        after = self.index[("VietinBank", "separate", "TT41", "2025-12-31")]
        item = compare(before, {**after, "total_rwa_vnd_bn": ""})
        self.assertEqual(item["net_published_bp"], Decimal("37"))
        self.assertEqual(item["status"], "ratio_only")
        self.assertIsNone(item["rwa_effect_bp"])

    def test_known_vib_exceptions_preserve_reported_values(self):
        row = self.index[("VIB", "separate", "TT41", "2021-12-31")]
        self.assertEqual(row["check"], "car_mismatch_component_gap")
        self.assertEqual(row["published_car_pct"], "11.70")
        self.assertEqual(row["recalculated_car_pct"], "11.72")
        self.assertEqual(Decimal(row["rwa_component_gap_vnd_bn"]), Decimal("-488"))
        row = self.index[("VIB", "separate", "TT14", "2026-06-30")]
        self.assertEqual(row["check"], "matched_component_gap")
        self.assertEqual(Decimal(row["rwa_component_gap_vnd_bn"]), Decimal("267.8715"))


if __name__ == "__main__":
    unittest.main()
