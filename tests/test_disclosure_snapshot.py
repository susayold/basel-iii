"""Guard the complete annual comparison and preserve source exceptions."""
import csv
import unittest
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
        for bank in ("VPBank", "Techcombank", "VIB"):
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

    def test_vietinbank_annual_coverage_preserves_missing_rwa(self):
        for scope in ("consolidated", "separate"):
            for year in range(2021, 2026):
                row = self.index[("VietinBank", scope, "TT41", f"{year}-12-31")]
                self.assertGreater(Decimal(row["published_car_pct"]), 0)
                self.assertEqual(row["check"], "ratio_only")
                self.assertEqual(row["total_rwa_vnd_bn"], "")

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
