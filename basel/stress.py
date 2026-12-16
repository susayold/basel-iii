"""Three-year sensitivities. Distinct from the instantaneous property grid."""

from .planning import project, decision
from .study import PLANS

SHOCKS = tuple(range(0, 11))
GROWTH = (0, 5, 10, 11, 12, 15, 20, 25, 30)


def boundary(cells):
    """Scan all points. Never extrapolate between observations."""
    hits = [i for i, r in enumerate(cells) if r["first_breach"]]
    if not hits:
        return {
            "status": "none_on_grid",
            "last_pass": cells[-1],
            "first_fail": None,
            "recovery": False,
        }
    i = hits[0]
    return {
        "status": "already_breached" if not i else "crossing",
        "last_pass": cells[i - 1] if i else None,
        "first_fail": cells[i],
        "recovery": any(not r["first_breach"] for r in cells[i + 1 :]),
    }


def run(book, capital, limits, config):
    """Shock annual inflow rates, *not* the stock NPL ratio. Hold all other rates fixed."""
    results, breaks, mixes = [], {}, []
    for growth in sorted(set(GROWTH) | {config["baseline_growth_pct"]}):
        points = []
        for shock in SHOCKS:
            # Flat annual stress path with base earnings, coverage, cure and write-off.
            case = dict(config["scenarios"]["base"], new_npl_pct=[shock] * 3)
            cfg = dict(config, scenarios={"base": case})
            result = project(book, capital, limits, cfg, "base", growth)
            d = decision(result, limits, None)
            first = d["first_breach"]
            cell = dict(
                growth=growth,
                new_npl_pct=shock,
                first_breach=first,
                ratios=d["years"][first - 1]["breached_limits"] if first else "",
                capital=d["equity_vnd"],
                binding=d["binding_ratio"],
                year=d["binding_year"],
                min_car=min(r["car_pct"] for r in d["years"]),
            )
            points.append(cell)
        results.extend(points)
        breaks[growth] = boundary(points)
    for name, shares in PLANS.items():
        for haircut in (0, 20):
            cfg = dict(config, new_loan_mix_pct=list(shares), haircut=haircut)
            for g in sorted(set(GROWTH) | {config["baseline_growth_pct"]}):
                d = decision(
                    project(book, capital, limits, cfg, "adverse", g), limits, None
                )
                for r in d["years"]:
                    mixes.append(
                        dict(
                            mix=name,
                            haircut=haircut,
                            growth=g,
                            year=r["year"],
                            first_breach=d["first_breach"],
                            capital=d["equity_vnd"],
                            **{
                                k: r[k]
                                for k in (
                                    "performing_rwa_vnd",
                                    "npl_rwa_vnd",
                                    "total_rwa_vnd",
                                    "cet1_pct",
                                    "tier1_pct",
                                    "car_pct",
                                    "breached_limits",
                                )
                            }
                        )
                    )
    return dict(grid=results, breaks=breaks, mixes=mixes)
