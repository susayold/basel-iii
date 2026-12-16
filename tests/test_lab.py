import unittest
from dataclasses import replace
from decimal import Decimal as D

from basel.__main__ import audit_vpbank, load_capital, ROOT
from basel.engine import BILLION, CCF, Capital, Exposure, calculate, corporate_weight, planning_limits
from basel.study import bridge, capital_bridge, demo_snapshots, property_shock, summarize


class StandardizedRules(unittest.TestCase):
    def test_ccf_and_specific_provision(self):
        values = {
            "cancellable": 10, "credit_card_unused": 10, "documentary_lc_le_1y": 20,
            "documentary_lc_gt_1y": 50, "performance_guarantee": 50, "irrevocable_loan": 100,
        }
        self.assertEqual(set(values) | {"none"}, set(CCF))
        for kind, ccf in values.items():
            with self.subTest(kind=kind):
                e = Exposure("S1", "O1", "sme", 10_000, accrued=100, undrawn=2_000,
                             commitment=kind, specific_provision=500)
                row = calculate([e])[0]
                self.assertEqual(row.ccf, ccf)
                self.assertEqual(row.gross, 10_100 + 20 * ccf)
                self.assertEqual(row.rwa, D(9_600 + 20 * ccf) * D(".85"))
        self.assertEqual(calculate([replace(e, specific_provision=20_000)])[0].rwa, 0)

    def test_corporate_matrix_boundaries(self):
        e = Exposure("C1", "O1", "corporate", 100, revenue=100 * BILLION,
                     assets=100, borrowings=25, equity=10)
        for revenue, expected in ((100*BILLION-1,125), (100*BILLION,110), (400*BILLION,95),
                                  (1500*BILLION,95), (1500*BILLION+1,80)):
            with self.subTest(revenue=revenue):
                self.assertEqual(corporate_weight(replace(e, revenue=revenue))[0], expected)
        self.assertEqual([corporate_weight(replace(e, borrowings=b))[0] for b in (24,25,50,51)],
                         [80,110,110,150])
        self.assertEqual(corporate_weight(replace(e, equity=0))[0], 200)
        self.assertEqual(corporate_weight(Exposure("C2", "O2", "corporate", 100, unavailable_reason="confirmed by analyst"))[0], 200)
        with self.assertRaisesRegex(ValueError, "all four"):
            replace(e, revenue=None)

    def test_mortgage_ltv_and_reclassification(self):
        e = Exposure("H1", "O1", "residential", 39, appraisal=100, repayment_source="outside_property")
        for principal, weight in ((39,25),(40,30),(59,30),(60,40),(79,40),(80,50),(90,60),(100,80),(101,100)):
            with self.subTest(ltv=principal):
                self.assertEqual(calculate([replace(e, principal=principal)])[0].weight, weight)
        financed = replace(e, principal=70, undrawn=35, commitment="cancellable")
        row = calculate([financed])[0]
        self.assertEqual((row.ltv_pct, row.gross, row.weight), (105, D("73.5"), 80))
        self.assertEqual(calculate([replace(financed, repayment_source="from_property")])[0].weight, 100)
        shock = calculate(property_shock([replace(e, principal=75)], 20))[0]
        self.assertEqual((shock.ltv_pct, shock.weight), (D("93.75"), 60))
        stressed = calculate(property_shock([replace(e, principal=86)], 20))[0]
        self.assertEqual((stressed.weight, stressed.weight_rule), (100, "16(2)(b)(ii); 17(5)(a)"))

    def test_retail_caps_use_obligor_and_pre_ccf(self):
        rows = [Exposure(f"R{i}", f"O{i}", "retail", 8 * BILLION) for i in range(500)]
        self.assertTrue(all(r.weight == 75 for r in calculate(rows)))
        with self.assertRaisesRegex(ValueError, "Article 21"):
            calculate(rows[:-1])
        modified = replace(rows[0], undrawn=1, commitment="credit_card_unused")
        with self.assertRaisesRegex(ValueError, "Article 21"):
            calculate([modified, *rows[1:]])
        with self.assertRaisesRegex(ValueError, "Article 21"):
            calculate(rows + [replace(rows[0], facility_id="R-extra", principal=1)])
        with self.assertRaisesRegex(ValueError, "unique facility"):
            calculate([rows[0], rows[0]])

    def test_ratio_formula_and_ccb_phase(self):
        c = Capital(*map(D, (60, 70, 80, 2, 1, 5, 7)))
        self.assertEqual(c.other_rwa, D("49.5"))
        self.assertEqual(c.ratios(D("950.5")), {"cet1":D(".06"), "tier1":D(".07"), "car":D(".08")})
        self.assertEqual(planning_limits(D(".09"), 1)["car"], D(".09"))
        self.assertEqual(planning_limits(D(".09"), 4)["car"], D(".105"))
        self.assertEqual(planning_limits(D(".115"), 6)["tier1"], D(".085"))

    def test_bridge_and_published_disclosures(self):
        a, b = demo_snapshots()
        c0, c1, _ = load_capital(ROOT / "data/capital.json")
        r0, r1 = calculate(a), calculate(b)
        s0, s1 = summarize(r0, c0), summarize(r1, c1)
        lines = bridge(r0, r1)
        self.assertTrue(all(row["after"] - row["before"] == row["change"] for row in lines))
        self.assertEqual(sum(row["change"] for row in lines), s1["customer_rwa"] - s0["customer_rwa"])
        self.assertEqual(sum(capital_bridge(s0, s1, lines)["rwa_steps"].values()),
                         s1["total_rwa"] - s0["total_rwa"])
        self.assertEqual([row["matches"] for row in audit_vpbank()], [True] * 4)


if __name__ == "__main__":
    unittest.main()
