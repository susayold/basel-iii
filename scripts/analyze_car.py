"""Attribute changes in annual TT41 CAR using published bank-level inputs."""
from decimal import Decimal as D

FIRST_YEAR, LAST_YEAR = 2021, 2025
COMPONENTS = ("credit", "counterparty", "operational", "market")
BPS = D(10000)
PCT = D(100)


def compare(before, after):
    """Use the earlier RWA for the capital step and later capital for the RWA step."""
    if any(before[key] != after[key] for key in ("bank", "scope", "framework")):
        raise ValueError("CAR comparisons require the same bank, scope and framework")
    car_before = D(before["published_car_pct"])
    car_after = D(after["published_car_pct"])
    numbers = {
        "capital_growth_pct": None, "rwa_growth_pct": None, "capital_effect_bp": None,
        "rwa_effect_bp": None, "net_recalculated_bp": None, "published_less_recalculated_bp": None,
        "own_funds_change_vnd_bn": None, "total_rwa_change_vnd_bn": None,
        **{f"{key}_rwa_change_vnd_bn": None for key in COMPONENTS},
        "rwa_component_residual_change_vnd_bn": None,
    }
    row = {
        "bank": after["bank"], "scope": after["scope"], "framework": after["framework"],
        "start": before["period"], "end": after["period"], "status": "ratio_only",
        "car_start_pct": car_before, "car_end_pct": car_after,
        "net_published_bp": (car_after - car_before) * 100,
        **numbers,
        "start_check": before["check"], "end_check": after["check"],
        "start_pdf": before["source_url"], "start_pages": before["source_pdf_pages"],
        "end_pdf": after["source_url"], "end_pages": after["source_pdf_pages"],
    }
    if not all(point[key] for point in (before, after)
               for key in ("own_funds_vnd_bn", "total_rwa_vnd_bn")):
        return row

    c0, c1 = (D(point["own_funds_vnd_bn"]) for point in (before, after))
    r0, r1 = (D(point["total_rwa_vnd_bn"]) for point in (before, after))
    capital_effect = (c1 - c0) / r0 * BPS
    rwa_effect = (c1 / r1 - c1 / r0) * BPS
    net = capital_effect + rwa_effect
    parts = {
        f"{key}_rwa_change_vnd_bn": D(after[f"{key}_rwa_vnd_bn"]) - D(before[f"{key}_rwa_vnd_bn"])
        for key in COMPONENTS
    }
    return {
        **row,
        "status": "attributed" if all(point["check"] in ("matched", "matched_derived")
                                      for point in (before, after)) else "source_exception",
        "capital_growth_pct": (c1 - c0) / c0 * PCT,
        "rwa_growth_pct": (r1 - r0) / r0 * PCT,
        "capital_effect_bp": capital_effect, "rwa_effect_bp": rwa_effect,
        "net_recalculated_bp": net,
        "published_less_recalculated_bp": row["net_published_bp"] - net,
        "own_funds_change_vnd_bn": c1 - c0, "total_rwa_change_vnd_bn": r1 - r0,
        **parts,
        "rwa_component_residual_change_vnd_bn": r1 - r0 - sum(parts.values()),
    }


def annual_disclosures(disclosures):
    """Select the five final TT41 dates retained for annual comparisons."""
    return [
        row for row in disclosures
        if row["framework"] == "TT41" and row["period"][4:] == "-12-31"
        and FIRST_YEAR <= int(row["period"][:4]) <= LAST_YEAR
    ]


def annual_attribution(disclosures):
    """Return each adjacent year and the direct first-to-last comparison by scope."""
    target = [f"{year}-12-31" for year in range(FIRST_YEAR, LAST_YEAR + 1)]
    groups = {}
    for row in annual_disclosures(disclosures):
        key = (row["bank"], row["scope"])
        group = groups.setdefault(key, {})
        if row["period"] in group:
            raise ValueError(f"Duplicate annual disclosure for {key} on {row['period']}")
        group[row["period"]] = row

    results = []
    for identity, group in sorted(groups.items()):
        if any(period not in group for period in target):
            raise ValueError(f"Expected five annual CAR observations for {identity}")
        rows = [group[period] for period in target]
        comparisons = [("full", rows[0], rows[-1])]
        comparisons.extend(("yoy", earlier, later) for earlier, later in zip(rows, rows[1:]))
        results.extend({"window": window, **compare(earlier, later)}
                       for window, earlier, later in comparisons)
    return results
