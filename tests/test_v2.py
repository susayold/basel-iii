from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase
from basel.engine import Exposure, calculate, corporate_weight, planning_limits
from basel.quality import Audit
from basel.__main__ import normalize
from basel.study import demo_snapshots, property_shock
from basel.stress import boundary

ROOT = Path(__file__).resolve().parents[1]


class Checks(TestCase):
    def test_batch(self):
        audit = Audit()
        for period in ("before", "after"):
            audit.read(ROOT / f"examples/bad-{period}.csv", period)
        self.assertTrue(audit.blocked)
        self.assertEqual(len(audit.issues), 12)
        self.assertIn("DUPLICATE", [x["code"] for x in audit.issues])

    def test_blank_is_not_confirmation(self):
        with self.assertRaisesRegex(ValueError, "confirm"):
            Exposure("C", "O", "corporate", 500)
        audit = Audit()
        rows = audit.read(ROOT / "examples/after.csv", "after")
        self.assertFalse(audit.blocked)
        self.assertEqual(corporate_weight(rows[2])[0], 200)
        self.assertEqual(audit.totals["after"]["principal"], 304800000000)

    def test_cross_period(self):
        e = Exposure("S", "P", "sme", 100)
        audit = Audit()
        a = audit.check([normalize(e, "2026-06-30")], "before")
        b = audit.check(
            [normalize(replace(e, obligor_id="P2", principal=200), "2026-09-30")],
            "after",
        )
        audit.reconcile(a, b, "2026-09-29")
        self.assertEqual(
            [r["code"] for r in audit.issues], ["ALIGN", "REUSED", "CHANGE"]
        )

    def test_ltv_edges(self):
        for source, weights in [
            ("outside_property", [25, 30, 40, 50, 60, 80]),
            ("from_property", [30, 40, 50, 70, 80, 100]),
        ]:
            for i, limit in enumerate([40, 60, 80, 90, 100]):
                for delta in (-1, 0, 1):
                    amount = limit * 100 + delta
                    # Low CCF keeps the exposure covered even above nominal 100% LTV.
                    e = Exposure(
                        "H",
                        "P",
                        "residential",
                        amount - 100,
                        undrawn=100,
                        commitment="cancellable",
                        appraisal=10000,
                        repayment_source=source,
                    )
                    self.assertEqual(
                        calculate([e])[0].weight, weights[i + (delta >= 0)]
                    )
        e = Exposure(
            "H",
            "P",
            "residential",
            89,
            appraisal=100,
            repayment_source="outside_property",
        )
        self.assertEqual(calculate(property_shock([e], 20))[0].weight, 100)

    def test_matrix_edges(self):
        e = Exposure(
            "C",
            "P",
            "corporate",
            10**9,
            assets=10000,
            revenue=1,
            borrowings=0,
            equity=1,
        )
        for bound, expected in [
            (100, [100, 80, 80]),
            (400, [80, 60, 60]),
            (1500, [60, 60, 50]),
        ]:
            self.assertEqual(
                [
                    corporate_weight(replace(e, revenue=bound * 10**9 + d))[0]
                    for d in (-1, 0, 1)
                ],
                expected,
            )
        for bound, expected in [(2500, [100, 125, 125]), (5000, [125, 125, 160])]:
            self.assertEqual(
                [
                    corporate_weight(replace(e, borrowings=bound + d))[0]
                    for d in (-1, 0, 1)
                ],
                expected,
            )

    def test_accrued_only_retail_obligor_is_flagged_during_input_audit(self):
        e = Exposure("R0", "O0", "retail", 0, accrued=1)
        audit = Audit()
        rows = audit.check([normalize(e, "2026-06-30")], "before")
        with self.assertRaisesRegex(ValueError, "retail test"):
            calculate(rows)
        self.assertTrue(audit.blocked)
        self.assertEqual(
            [(i["line"], i["facility_id"], i["code"]) for i in audit.issues],
            [(2, "R0", "POOL")],
        )

    def test_retail_absolute_limit(self):
        for delta in (-1, 0, 1):
            rows = [Exposure(str(i), str(i), "retail", 8000000000) for i in range(501)]
            rows.append(Exposure("X", "X", "retail", 8000000000 + delta))
            if delta > 0:
                with self.assertRaises(ValueError):
                    calculate(rows)
            else:
                self.assertEqual(calculate(rows)[-1].weight, 75)

    def test_retail_relative_limit(self):
        for delta in (-1, 0, 1):
            rows = [Exposure(str(i), str(i), "retail", 998) for i in range(500)]
            rows.extend(
                [
                    Exposure("X", "P", "retail", 400),
                    Exposure("Y", "P", "retail", 600 + delta),
                ]
            )
            if delta > 0:
                with self.assertRaises(ValueError):
                    calculate(rows)
            else:
                self.assertEqual(calculate(rows)[-1].weight, 75)

    def test_manual_samples(self):
        by_id = {r.exposure.facility_id: r for r in calculate(demo_snapshots()[1])}
        self.assertEqual(by_id["S001"].rwa, 2983500000)
        self.assertEqual(by_id["C001"].rwa, 7923000000)
        self.assertEqual(by_id["H000"].rwa, 386250000)
        for year, rate in enumerate([".08625", ".0925", ".09875", ".105", ".105"], 1):
            self.assertEqual(planning_limits(D(".08"), year)["car"], D(rate))

    def test_reverse_grid(self):
        def scan(*values):
            return boundary(
                [dict(new_npl_pct=i, first_breach=v) for i, v in enumerate(values)]
            )

        self.assertEqual(scan(None, None)["status"], "none_on_grid")
        self.assertEqual(scan(1, 2)["status"], "already_breached")
        r = scan(None, 2, None, 3)
        self.assertTrue(r["recovery"])
        self.assertEqual(
            (r["last_pass"]["new_npl_pct"], r["first_fail"]["new_npl_pct"]), (0, 1)
        )

    def test_vib_reconstruction(self):
        total = 221359 + 574 + D("12.5") * (2003 + 25)
        self.assertEqual(total - 246795, 488)
        self.assertEqual(round(D(2893400) / 246795, 2), D("11.72"))
        self.assertEqual(round(D(2893400) / total, 2), D("11.70"))
