"""Synthetic snapshots and capital planning. No customer records are used."""
from collections import defaultdict
from dataclasses import replace
from decimal import Decimal as D

from .engine import BILLION, ZERO, Exposure, calculate

MILLION = 10**6
PLANS = {
    "sme_led": (65, 15, 20),
    "balanced": (40, 20, 40),
    "mortgage_led": (20, 15, 65),
}
SHOCKS = (0, 5, 10, 15, 20)


def demo_snapshots():
    before = []
    for i in range(120):
        before.append(Exposure(
            f"S{i:03}", f"SME{i:03}", "sme", (2600 + 210 * (i % 15)) * MILLION,
            accrued=8 * MILLION, undrawn=700 * MILLION,
            commitment="performance_guarantee" if i % 4 == 0 else "irrevocable_loan",
            specific_provision=8 * MILLION,
        ))
    for i in range(24):
        before.append(Exposure(
            f"C{i:03}", f"CORP{i:03}", "corporate", (4500 + 600 * (i % 12)) * MILLION,
            undrawn=1000 * MILLION, commitment="documentary_lc_le_1y" if i % 2 else "documentary_lc_gt_1y",
            specific_provision=18 * MILLION, assets=2000 * BILLION,
            revenue=(90, 100, 400, 1500, 1501)[i % 5] * BILLION,
            borrowings=(480, 500, 1000, 1020)[i % 4] * BILLION, equity=400 * BILLION,
        ))
    for i in range(750):
        before.append(Exposure(
            f"R{i:03}", f"RET{i:03}", "retail", (140 + 20 * (i % 8)) * MILLION,
            undrawn=25 * MILLION, commitment="credit_card_unused",
        ))
    for i in range(100):
        before.append(Exposure(
            f"H{i:03}", f"HOME{i:03}", "residential", (1250 + 95 * (i % 18)) * MILLION,
            appraisal=(3400 + 150 * (i % 5)) * MILLION,
            repayment_source="from_property" if i % 9 == 0 else "outside_property",
        ))

    after = []
    for i, e in enumerate(before):
        if i % 113 == 0:
            continue
        changes = {"principal": e.principal + (i % 5 - 1) * e.principal // 100}
        if e.segment == "corporate" and i % 4 == 1:
            changes["borrowings"] = 1020 * BILLION
        if e.appraisal and i % 7 == 0:
            changes["appraisal"] = e.appraisal * 95 // 100
        after.append(replace(e, **changes))
    after.extend(new_loans((14 * BILLION, 3 * BILLION, 9 * BILLION), prefix="Q3"))
    return before, after


def new_loans(amounts, prefix="NEW"):
    customers = (40, 750, 100)
    segments = ("sme", "retail", "residential")
    loans = []
    for segment, amount, count in zip(segments, amounts, customers):
        if not amount:
            continue
        per_ticket, remainder = divmod(amount, count)
        for i in range(count):
            principal = per_ticket + (i < remainder)
            if not principal:
                break
            key = f"{prefix}-{segment}-{i:03}"
            property_fields = {}
            if segment == "residential":
                property_fields = {
                    "appraisal": (principal * 100 + 69) // 70,
                    "repayment_source": "outside_property",
                }
            loans.append(Exposure(key, key, segment, principal, **property_fields))
    return loans


def property_shock(exposures, haircut_pct):
    if type(haircut_pct) is not int or not 0 <= haircut_pct < 100:
        raise ValueError("property haircut must be an integer percent in [0, 99]")
    return [
        replace(e, appraisal=e.appraisal * (100 - haircut_pct) // 100) if e.appraisal else e
        for e in exposures
    ]


def summarize(rows, capital):
    segments = defaultdict(lambda: dict(count=0, drawn=0, undrawn=0, gross=ZERO, net=ZERO, rwa=ZERO))
    for row in rows:
        bucket = segments[row.exposure.segment]
        bucket["count"] += 1
        bucket["drawn"] += row.exposure.principal
        bucket["undrawn"] += row.exposure.undrawn
        for key in ("gross", "net", "rwa"):
            bucket[key] += getattr(row, key)
    customer_rwa = sum((r.rwa for r in rows), ZERO)
    return {
        "facilities": len(rows),
        "drawn": sum(r.exposure.principal for r in rows),
        "customer_rwa": customer_rwa,
        "other_rwa": capital.other_rwa,
        "total_rwa": customer_rwa + capital.other_rwa,
        "capital": capital.capitals(),
        "ratios": capital.ratios(customer_rwa),
        "segments": dict(segments),
    }


def bridge(before, after):
    """Exposure movement at old weight, then reweight at final exposure."""
    old = {r.exposure.facility_id: r for r in before}
    new = {r.exposure.facility_id: r for r in after}
    result = []
    for facility_id in sorted(old.keys() | new.keys()):
        prev, curr = old.get(facility_id), new.get(facility_id)
        balance = reweight = entries = exits = ZERO
        if prev and curr:
            if prev.exposure.obligor_id != curr.exposure.obligor_id:
                raise ValueError(f"{facility_id}: facility ID reused for a different obligor")
            balance = (curr.net - prev.net) * prev.weight / 100
            reweight = curr.net * (curr.weight - prev.weight) / 100
        elif curr:
            entries = curr.rwa
        else:
            exits = -prev.rwa
        result.append({
            "facility_id": facility_id, "segment_before": prev.exposure.segment if prev else "",
            "segment_after": curr.exposure.segment if curr else "",
            "before": prev.rwa if prev else ZERO, "after": curr.rwa if curr else ZERO,
            "entries": entries, "exits": exits, "exposure_effect": balance,
            "weight_effect": reweight, "change": entries + exits + balance + reweight,
        })
    return result


def capital_bridge(before_summary, after_summary, lines):
    keys = ("entries", "exits", "exposure_effect", "weight_effect")
    steps = {k: sum((r[k] for r in lines), ZERO) for k in keys}
    steps["other_rwa"] = after_summary["other_rwa"] - before_summary["other_rwa"]
    if before_summary["total_rwa"] + sum(steps.values()) != after_summary["total_rwa"]:
        raise ArithmeticError("RWA bridge fails to reconcile")
    old_car = before_summary["ratios"]["car"]
    new_car = after_summary["ratios"]["car"]
    intermediate = after_summary["capital"]["car"] / before_summary["total_rwa"]
    return {
        "rwa_steps": steps,
        "car_bps": {"capital": (intermediate - old_car) * 10000,
                    "rwa": (new_car - intermediate) * 10000,
                    "total": (new_car - old_car) * 10000},
    }


def scenario_grid(exposures, capital, limits):
    exposures = tuple(exposures)
    funded = sum(e.principal for e in exposures)
    grid = []
    # Each simulated new loan gets a distinct obligor; retail eligibility is rechecked
    # on the combined stressed snapshot before any ratio is published.
    for haircut in SHOCKS:
        shocked_book = property_shock(exposures, haircut)
        for plan, shares in PLANS.items():
            for growth in range(31):
                increase = funded * growth // 100
                sme = increase * shares[0] // 100
                retail = increase * shares[1] // 100
                simulated = property_shock(new_loans((sme, retail, increase - sme - retail)), haircut)
                customer_rwa = sum((r.rwa for r in calculate(shocked_book + simulated)), ZERO)
                total_rwa = customer_rwa + capital.other_rwa
                ratios = capital.ratios(customer_rwa)
                buffers = {k: capital.capitals()[k] - limits[k] * total_rwa for k in limits}
                binding = min(limits, key=lambda k: buffers[k] / limits[k])
                grid.append({
                    "plan": plan, "growth_pct": growth, "haircut_pct": haircut,
                    "new_drawn": increase, "customer_rwa": customer_rwa, "total_rwa": total_rwa,
                    "cet1_pct": ratios["cet1"] * 100, "tier1_pct": ratios["tier1"] * 100,
                    "car_pct": ratios["car"] * 100, "car_buffer_vnd": buffers["car"],
                    "binding_constraint": binding, "meets_limits": all(v >= 0 for v in buffers.values()),
                })
    return grid
