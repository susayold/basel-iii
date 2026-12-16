"""Release tests for the CLI, published bundle, signed-off figures and report inputs."""

from pathlib import Path
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from decimal import Decimal as D
from openpyxl import load_workbook
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "out"
SITE = LAB / "site"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_cli(root, source, prefix="", expected=0):
    dest = root / prefix if prefix else root / "success"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "basel",
            "--before",
            str(source / (prefix + "before.csv")),
            "--after",
            str(source / (prefix + "after.csv")),
            "--out",
            str(dest),
        ],
        cwd=ROOT,
        capture_output=True,
    )
    assert result.returncode == expected, result.stderr
    print("CLI", source, prefix or "valid", expected)
    paths = list(dest.glob("run-*"))
    assert len(paths) == 1
    return paths[0]


def inputs():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        bad = run_cli(root, ROOT / "examples", "bad-", 2)
        assert rows(bad / "exceptions.csv") == rows(ROOT / "examples/exceptions.csv")
        assert (
            not (bad / "summary.json").exists()
            and not (bad / "capital-plan.csv").exists()
        )
        alt = run_cli(root, ROOT / "examples")
        assert read(alt / "summary.json")["after"]["customer_rwa"] == "280570000000"
        assert len(rows(alt / "capital-plan.csv")) == 558
        replay = run_cli(root / "roundtrip", LAB, "snapshot-")
        for name in [
            "capital-plan.csv",
            "movement-by-facility.csv",
            "loan-rwa-after.csv",
            "loan-rwa-before.csv",
        ]:
            assert (LAB / name).read_bytes() == (replay / name).read_bytes(), name
        assert read(replay / "summary.json")["scope"] == "custom inputs"
        refused = subprocess.run(
            [
                sys.executable,
                "scripts/build_site.py",
                "--reuse-lab",
                "--lab",
                str(replay),
                "--dest",
                str(root / "refused"),
            ],
            cwd=ROOT,
            capture_output=True,
        )
        assert refused.returncode == 2 and not (root / "refused").exists()


def verify():
    payload = (SITE / "payload.js").read_text(encoding="utf8")
    data = json.loads(
        payload.removeprefix("globalThis.BASEL = ").strip().removesuffix(";")
    )
    assert data["summary"] == read(LAB / "summary.json") and data["planning"] == read(
        LAB / "capital-plan.json"
    )
    assert data["sensitivity"] == read(LAB / "sensitivity.json")
    assert data["disclosures"] == rows(SITE / "bank-disclosures.csv")
    assert (
        len(rows(SITE / "annual-bank-disclosures.csv")) == 40
        and len(data["disclosures"]) == 70
    )
    assert data["issues"] == rows(SITE / "examples/exceptions.csv")
    assert data["rules"] == rows(SITE / "rules.csv")
    assert len(data["rules"]) == 12 and all(
        r["source"].startswith("https://") for r in data["rules"]
    )
    for key, f in [
        ("before", "loan-rwa-before.csv"),
        ("after", "loan-rwa-after.csv"),
        ("moves", "movement-by-facility.csv"),
    ]:
        assert data["loans"][key] == rows(SITE / f)
    for key in ["before", "after"]:
        records = data["loans"][key]
        assert (
            len(records) == data["audit"][key]["read"] == data["audit"][key]["parsed"]
        )
        assert (
            sum(int(r["principal"]) for r in records) == data["audit"][key]["principal"]
        )
    assert (
        hashlib.sha256((SITE / "capital-plan.csv").read_bytes()).hexdigest()
        == "55b6f17fd65b5883181d15c5b0bb39815273b6611c43eb1904055c37da964dc1"
    )
    assert len(rows(SITE / "scenario-grid.csv")) == 465
    assert len(rows(SITE / "capital-plan.csv")) == 558
    stress = data["sensitivity"]
    assert len(stress["grid"]) == 99 and len(stress["mixes"]) == 162
    for g, b in stress["breaks"].items():
        grid = [r for r in stress["grid"] if str(r["growth"]) == g]
        idx = next((i for i, r in enumerate(grid) if r["first_breach"]), len(grid))
        assert b["last_pass"] == (grid[idx - 1] if idx else None)
        assert b["first_fail"] == (grid[idx] if idx < len(grid) else None)
    assert stress["breaks"]["15"]["first_fail"]["new_npl_pct"] == 6
    for k, filename in [("grid", "reverse.csv"), ("mixes", "mix.csv")]:
        assert [
            {key: str(val) if val is not None else "" for key, val in r.items()}
            for r in stress[k]
        ] == rows(SITE / filename)
    for r in stress["mixes"]:
        if r["mix"] == "balanced" and r["haircut"] == 0:
            choice = data["planning"]["choices"]["adverse"][str(r["growth"])]
            assert choice["years"][r["year"] - 1]["car_pct"] == r["car_pct"]
    r = load_workbook(SITE / "RWA-Calculation.xlsx", data_only=True)
    assert all(r["RWA"][f"K{i}"].value == 0 for i in range(5, 9))
    assert r["Bridge"]["C12"].value == 0 and r["VIB"]["B13"].value == -488
    for i in range(5, 9):
        loan = next(
            x
            for x in data["loans"]["after"]
            if x["facility_id"] == r["RWA"][f"A{i}"].value
        )
        assert D(str(r["RWA"][f"I{i}"].value)) * 10**6 == D(loan["customer_rwa"])
    cap = load_workbook(SITE / "Capital-Planning.xlsx", data_only=True)["Capital"]
    assert round(cap["D18"].value * 1e9) == int(
        data["planning"]["choices"]["adverse"]["15"]["equity_vnd"]
    )
    assert cap["K6"].value == "BREACH" and cap["K10"].value == "PASS"
    for i, rule in enumerate(data["rules"], 5):
        assert (
            load_workbook(SITE / "Regulatory-Mapping.xlsx", data_only=True)["Rules"][
                f"C{i}"
            ].value
            == rule["formula"]
        )
    assert (
        load_workbook(SITE / "Data-Quality.xlsx", data_only=True)["Exceptions"].max_row
        == 16
    )
    for name, pages, check in [
        ("Validation-Report", 1, "247,283"),
        ("Executive-Summary", 1, "8,696,415,933"),
        ("Technical-Documentation", 2, "S001"),
    ]:
        pdf = PdfReader(SITE / (name + ".pdf"))
        assert len(pdf.pages) == pages and check in pdf.pages[0].extract_text(), name
    print(
        "Verified Web, baseline, exports, control samples, 99 shocks, 162 mix-years, Excel and PDF evidence."
    )


if __name__ == "__main__":
    verify()
    if "--bundle-only" not in sys.argv:
        inputs()
