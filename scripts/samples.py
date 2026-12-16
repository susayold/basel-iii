"""Independent, fictional data for the two-period acceptance test."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from basel.__main__ import normalize, write_csv
from basel.engine import Exposure
from basel.quality import Audit


def generate(target):
    target.mkdir(parents=True, exist_ok=True)
    audit = Audit()
    for i, day in enumerate(["2026-06-30", "2026-09-30"]):
        period = ("before", "after")[i]
        book = [
            Exposure("A1", "P1", "sme", 220_000_000_000 + i * 10**9),
            Exposure(
                "B2",
                "P2",
                "corporate",
                80_000_000_000,
                revenue=99_000_000_000 + i * 10**9,
                assets=500_000_000_000,
                borrowings=125_000_000_000,
                equity=60_000_000_000,
            ),
            Exposure(
                "D4",
                "P4",
                "corporate",
                2_000_000_000,
                unavailable_reason="Absence confirmed, established firm",
            ),
            Exposure(
                "M3",
                "P3",
                "residential",
                1_800_000_000,
                appraisal=3_100_000_000 - i * 100_000_000,
                repayment_source="outside_property",
            ),
        ]
        rows = [normalize(e, day) for e in book]
        write_csv(target / (period + ".csv"), rows)
        if not i:
            rows[0].update(currency="USD", principal=-1)
            rows[1].update(revenue="", financial_status="pending")
            rows[2].update(reason="")
            rows[3].update(appraisal=0, repayment_source="")
        else:
            rows[0].update(credit_status="npl", undrawn=500000)
            rows[1].update(assets="", borrowings="")
            rows[2].update(credit_status="unknown")
            rows[3].update(facility_id="A1")
        write_csv(target / ("bad-" + period + ".csv"), rows)
        audit.check(rows, period)
    audit.save(target)


if __name__ == "__main__":
    generate(ROOT / "examples")
