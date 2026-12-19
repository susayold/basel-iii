"""Make the standalone static portfolio site from the committed snapshot and the Basel lab."""

import argparse
import csv
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from analyze_car import annual_attribution, annual_disclosures

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", type=Path, default=ROOT / "out")
    parser.add_argument("--dest", type=Path, default=ROOT / "out/site")
    parser.add_argument(
        "--reuse-lab",
        action="store_true",
        help="Reuse the default synthetic lab outputs",
    )
    args = parser.parse_args()
    if not args.reuse_lab:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "basel",
                "--stress",
                "--out",
                str(args.lab.resolve()),
            ],
            cwd=ROOT,
            check=True,
        )
    data = ROOT / "data/bank-disclosures.csv"
    summary = json.loads((args.lab / "summary.json").read_text(encoding="utf-8"))
    if summary["scope"] != "synthetic case":
        parser.error("The public demo requires the default synthetic portfolio")
    disclosures = read_csv(data)
    attribution = annual_attribution(disclosures)
    stamp = subprocess.check_output(
        ["git", "log", "-1", "--format=%h · %cI"], cwd=ROOT, text=True, encoding="utf-8"
    ).strip() if (ROOT / '.git').exists() else 'archive'
    stamp = (
        stamp.split()[0]
        + " · "
        + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    )
    payload = {
        "stamp": stamp,
        "loans": {
            "before": read_csv(args.lab / "loan-rwa-before.csv"),
            "after": read_csv(args.lab / "loan-rwa-after.csv"),
            "moves": read_csv(args.lab / "movement-by-facility.csv"),
        },
        "audit": json.loads((args.lab / "input-check.json").read_text()),
        "sensitivity": json.loads((args.lab / "sensitivity.json").read_text()),
        "issues": read_csv(ROOT / "examples/exceptions.csv"),
        "rules": read_csv(ROOT / "docs/rules.csv"),
        "disclosures": disclosures,
        "attribution": attribution,
        "summary": summary,
        "planning": json.loads(
            (args.lab / "capital-plan.json").read_text(encoding="utf-8")
        ),
        "scenarios": read_csv(args.lab / "scenario-grid.csv"),
    }
    public = (
        "index.html",
        "research.html",
        "desk.js",
        "view.css",
        "view.js",
        "study.js",
        *(f"capital-{i:02}.png" for i in range(1, 10)),
        "desk.css",
        "styles.css",
        "app.js",
        "analysis.js",
        "planning.js",
    )
    args.dest.mkdir(parents=True, exist_ok=True)
    for name in public:
        shutil.copyfile(ROOT / "site" / name, args.dest / name)
    (args.dest / "payload.js").write_text(
        "globalThis.BASEL = "
        + json.dumps(payload, ensure_ascii=False, default=str).replace("<", r"\u003c")
        + ";\n",
        encoding="utf-8",
    )
    shutil.copyfile(data, args.dest / data.name)
    write_csv(args.dest / "car-attribution.csv", attribution)
    write_csv(
        args.dest / "annual-bank-disclosures.csv", annual_disclosures(disclosures)
    )
    for name in (
        "capital-lab.html",
        "scenario-grid.csv",
        "loan-rwa-after.csv",
        "capital-plan.csv",
    ):
        shutil.copyfile(args.lab / name, args.dest / name)
    for name in (
        "reverse.csv",
        "mix.csv",
        "loan-rwa-before.csv",
        "movement-by-facility.csv",
        "snapshot-after.csv",
        "snapshot-before.csv",
    ):
        shutil.copyfile(args.lab / name, args.dest / name)
    shutil.copyfile(
        ROOT / "data/planning-scenarios.json", args.dest / "assumptions.json"
    )
    shutil.copyfile(ROOT / "docs/rules.csv", args.dest / "rules.csv")
    for report in (ROOT / "docs/reports").glob("*"):
        if report.suffix in (".pdf", ".xlsx"):
            shutil.copyfile(report, args.dest / report.name)
    (args.dest / "examples").mkdir(exist_ok=True)
    for f in (
        "after.csv",
        "before.csv",
        "bad-after.csv",
        "bad-before.csv",
        "exceptions.csv",
    ):
        shutil.copyfile(ROOT / "examples" / f, args.dest / "examples" / f)
    (args.dest / ".nojekyll").touch()
    print(f"Website: {args.dest.resolve() / 'index.html'}")


if __name__ == "__main__":
    main()
