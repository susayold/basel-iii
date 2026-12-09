"""Make the standalone static portfolio site from the committed snapshot and the Basel lab."""
import argparse
import csv
import json
import shutil
import subprocess
import sys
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
    parser.add_argument("--reuse-lab", action="store_true", help="Reuse the default synthetic lab outputs")
    args = parser.parse_args()
    if not args.reuse_lab:
        subprocess.run([sys.executable, "-m", "basel", "--out", str(args.lab.resolve())],
                       cwd=ROOT, check=True)
    data = ROOT / "data/bank-disclosures.csv"
    summary = json.loads((args.lab / "summary.json").read_text(encoding="utf-8"))
    if summary["scope"] != "synthetic case":
        parser.error("The public demo requires the default synthetic portfolio")
    disclosures = read_csv(data)
    attribution = annual_attribution(disclosures)
    payload = {
        "disclosures": disclosures,
        "attribution": attribution,
        "summary": summary,
        "planning": json.loads((args.lab / "capital-plan.json").read_text(encoding="utf-8")),
        "scenarios": read_csv(args.lab / "scenario-grid.csv"),
    }
    public = ("index.html", "styles.css", "app.js", "analysis.js", "planning.js")
    args.dest.mkdir(parents=True, exist_ok=True)
    for name in public:
        shutil.copyfile(ROOT / "site" / name, args.dest / name)
    (args.dest / "payload.js").write_text(
        "globalThis.BASEL = " + json.dumps(payload, ensure_ascii=False, default=str).replace("<", r"\u003c") + ";\n",
        encoding="utf-8",
    )
    shutil.copyfile(data, args.dest / data.name)
    write_csv(args.dest / "car-attribution.csv", attribution)
    write_csv(args.dest / "annual-bank-disclosures.csv", annual_disclosures(disclosures))
    for name in ("capital-lab.html", "scenario-grid.csv", "loan-rwa-after.csv", "capital-plan.csv"):
        shutil.copyfile(args.lab / name, args.dest / name)
    print(f"Website: {args.dest.resolve() / 'index.html'}")


if __name__ == "__main__":
    main()
