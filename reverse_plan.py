"""Reverse stress grid using the existing three-year capital engine."""
import json
from decimal import Decimal as D
from pathlib import Path
from basel.__main__ import load_capital
from basel.engine import planning_limits
from basel.planning import load_config, project, decision, fund
from basel.study import demo_snapshots

ROOT = Path(__file__).parent


def run():
    _, book = demo_snapshots()
    _, capital, settings = load_capital(ROOT / "data/capital.json")
    limits = planning_limits(D(settings["internal_car_pct"]) / 100, settings["adoption_year"])
    grid = []
    for growth in (0, 5, 10, 11, 12, 15, 20, 25, 30):
        for coverage in (0, 5, 10):
            for margin in (0, 50, 100):
                for shock in range(0, 401, 25):
                    config = load_config(ROOT / "data/planning-scenarios.json")
                    s = config["scenarios"]["adverse"]
                    for key, delta in (("new_npl_pct", D(shock)/100),
                                       ("npl_coverage_pct", coverage),
                                       ("pre_provision_margin_pct", -D(margin)/100)):
                        s[key] = [v + delta for v in s[key]]
                    rows = project(book, capital, limits, config, "adverse", growth)
                    result = decision(rows, limits, None)
                    need = int(result["equity_vnd"])
                    if need:
                        assert any(x["breached_limits"] for x in fund(rows, limits, D(need-1)))
                    years = result["years"]
                    grid.append(dict(g=growth, c=coverage, m=margin, n=shock,
                        first=next((r["year"] for r in years if r["breached_limits"]), 0),
                        capital=need, binding=result["binding_ratio"], year=result["binding_year"],
                        paths=[[round(float(r[k+"_pct"]), 4) for k in ("cet1","tier1","car")] for r in years]))
    assert len(grid) == 1377
    base = {r['g']: r for r in grid if r['c']==r['n']==r['m']==0}
    assert base[15]['capital']==8696415933 and base[15]['first']==2
    assert base[11]['capital']==0 and base[12]['capital']>0
    return grid


if __name__ == "__main__":
    (ROOT / "reverse.json").write_text(json.dumps(run(), separators=(',',':'))+'\n')
