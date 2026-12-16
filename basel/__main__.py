"""Run: python -m basel [--out out]. All money inputs are VND."""

import argparse
import csv
import json

from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

from .engine import Capital, calculate, planning_limits
from .planning import build_plan, export_rows, load_config
from .study import (
    PLANS,
    bridge,
    capital_bridge,
    demo_snapshots,
    scenario_grid,
    summarize,
)

from .quality import Audit, record, FIELDS
from .stress import run as stress_run
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def load_capital(path):
    with path.open(encoding="utf-8-sig") as handle:
        data = json.load(handle, parse_float=D)

    def period(key):
        return Capital(**{name: D(amount) for name, amount in data[key].items()})

    return period("before"), period("after"), data["planning"]


def audit_vpbank():
    """Disclosure arithmetic only, using published aggregate TT41 RWA."""
    with (ROOT / "data/vpbank-disclosure.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        result = []
        for row in csv.DictReader(handle):
            ratio = D(row["own_funds_vnd_bn"]) * 100 / D(row["total_rwa_vnd_bn"])
            rounded = ratio.quantize(D(".01"), rounding=ROUND_HALF_UP)
            published = D(row["published_car_pct"])
            result.append(
                {
                    **row,
                    "recalculated_car_pct": rounded,
                    "matches": rounded == published,
                }
            )
    return result


def write_csv(path, records):
    rows = list(records)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def row_records(rows):
    for row in rows:
        yield {
            **{k: getattr(row.exposure, k) for k in FIELDS},
            "gross_e": row.gross,
            "net_e": row.net,
            "ccf_pct": row.ccf,
            "ccf_citation": row.ccf_rule,
            "rw_pct": row.weight,
            "rw_citation": row.weight_rule,
            "ltv_pct": row.ltv_pct,
            "customer_rwa": row.rwa,
        }


def normalize(e, day):
    return {k: "" if v is None else v for k, v in record(e, day).items()}


def main():
    parser = argparse.ArgumentParser(
        description="Vietnam credit RWA and capital planning lab"
    )
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--before", type=Path, help="Earlier exposure snapshot CSV")
    parser.add_argument("--after", type=Path, help="Later exposure snapshot CSV")
    parser.add_argument("--capital", type=Path, default=ROOT / "data/capital.json")
    parser.add_argument(
        "--assumptions", type=Path, default=ROOT / "data/planning-scenarios.json"
    )
    parser.add_argument(
        "--stress",
        action="store_true",
        help="Also run three-year reverse and mix sensitivities",
    )
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if bool(args.before) != bool(args.after):
        parser.error("--before and --after must be supplied together")
    if (
        args.before
        or args.validate_only
        or args.assumptions != ROOT / "data/planning-scenarios.json"
        or args.capital != ROOT / "data/capital.json"
    ):
        args.out = args.out / datetime.now(timezone.utc).strftime(
            "run-%Y%m%dT%H%M%S%fZ"
        )
    args.out.mkdir(parents=True, exist_ok=True)
    audit = Audit()
    try:
        assumptions = load_config(args.assumptions)
        if args.before:
            before, after = [
                audit.read(path, period)
                for path, period in ((args.before, "before"), (args.after, "after"))
            ]
        else:
            first, last = demo_snapshots()
            before = audit.check([normalize(e, "2026-06-30") for e in first], "before")
            after = audit.check([normalize(e, "2026-09-30") for e in last], "after")
        audit.reconcile(before, after, assumptions["base_date"])
        audit.save(args.out)
        (args.out / "input-check.json").write_text(json.dumps(audit.totals, indent=2))
        if audit.blocked:
            parser.exit(2, f"Input blocked. See {args.out / 'exceptions.csv'}\n")
        capital0, capital1, config = load_capital(args.capital)
        limits = planning_limits(
            D(config["internal_car_pct"]) / 100, config["adoption_year"]
        )
        rows0, rows1 = calculate(before), calculate(after)
        s0, s1 = summarize(rows0, capital0), summarize(rows1, capital1)
        for label, summary in [("before", s0), ("after", s1)]:
            totals = audit.totals[label]
            if (
                totals["read"] != summary["facilities"]
                or totals["principal"] != summary["drawn"]
            ):
                raise ArithmeticError("Rejected incomplete snapshot")
        movements = bridge(rows0, rows1)
        deltas = capital_bridge(s0, s1, movements)
        if args.validate_only:
            print(f"Validated inputs: {args.out.resolve()}")
            return
        grid = scenario_grid(after, capital1, limits)
        published = audit_vpbank()
        plan = build_plan(after, capital1, s1, limits, assumptions)
        if args.stress:
            sensitivity = stress_run(after, capital1, limits, assumptions)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        ArithmeticError,
        csv.Error,
        AttributeError,
    ) as error:
        audit.issue(
            "run",
            0,
            "",
            "config",
            str(error),
            "RUN",
            "Review input files, pool and assumptions",
        )
        audit.save(args.out)
        parser.exit(2, f"Input or reconciliation error: {error}\n")

    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "snapshot-before.csv", audit.export("before", before))
    write_csv(args.out / "snapshot-after.csv", audit.export("after", after))
    write_csv(args.out / "loan-rwa-before.csv", row_records(rows0))
    write_csv(args.out / "loan-rwa-after.csv", row_records(rows1))
    write_csv(args.out / "movement-by-facility.csv", movements)
    write_csv(args.out / "scenario-grid.csv", grid)
    write_csv(args.out / "vpbank-car-check.csv", published)
    if args.stress:
        write_csv(args.out / "reverse.csv", sensitivity["grid"])
        write_csv(args.out / "mix.csv", sensitivity["mixes"])
        (args.out / "sensitivity.json").write_text(json.dumps(sensitivity, default=str))
    write_csv(args.out / "capital-plan.csv", export_rows(plan))
    (args.out / "capital-plan.json").write_text(
        json.dumps(plan, default=str, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    report = {
        "scope": (
            "custom inputs"
            if args.before
            or args.capital != ROOT / "data/capital.json"
            or args.assumptions != ROOT / "data/planning-scenarios.json"
            else "synthetic case"
        ),
        "planning": config,
        "dates": audit.days,
        "limits": limits,
        "mix_pct_sme_retail_mortgage": PLANS,
        "before": s0,
        "after": s1,
        "bridge": deltas,
    }
    (args.out / "summary.json").write_text(
        json.dumps(report, default=str, indent=2) + "\n", encoding="utf-8"
    )
    payload = json.dumps(
        {"summary": report, "scenarios": grid}, default=str, ensure_ascii=False
    )
    dashboard = (ROOT / "basel/dashboard.html").read_text(encoding="utf-8")
    dashboard = dashboard.replace("__LAB_PAYLOAD__", payload.replace("<", r"\u003c"))
    (args.out / "capital-lab.html").write_text(dashboard, encoding="utf-8")

    print(
        f"Customer RWA: {s0['customer_rwa']/10**9:,.2f} -> {s1['customer_rwa']/10**9:,.2f} bn VND"
    )
    print(f"CAR: {s0['ratios']['car']:.2%} -> {s1['ratios']['car']:.2%}")
    print(
        f"VPBank disclosure arithmetic: {sum(r['matches'] for r in published)}/{len(published)} match"
    )
    print(f"Results: {args.out.resolve()}")


if __name__ == "__main__":
    main()
