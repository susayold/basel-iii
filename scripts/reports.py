"""Print the three English briefs using the calculated demo results and verified public sources."""

import json
import csv
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys

root = Path(__file__).resolve().parents[1]
out = root / "out"
dest = root / "docs/reports"
dest.mkdir(exist_ok=True)
plan = json.loads((out / "capital-plan.json").read_text(encoding="utf8"))["choices"][
    "adverse"
]
a = plan["15"]
equity = int(a["equity_vnd"])
assert (
    equity == 8696415933
    and a["maximum_growth_pct"] == 11
    and a["first_car_breach"] == 2
)
assert len(list(csv.DictReader((out / "reverse.csv").open(encoding="utf-8-sig")))) == 99
css = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#133935;font:11pt/1.47 Arial,sans-serif}section{width:210mm;height:296mm;padding:17mm 18mm;position:relative;break-after:page}section:last-child{break-after:auto}header,footer{font:700 9pt Arial;letter-spacing:.6px;color:#166554;display:flex;justify-content:space-between;border-bottom:2px solid #1a6759;padding-bottom:12px}footer{position:absolute;bottom:15mm;left:18mm;right:18mm;border:none;border-top:1px solid #a8c6bd;padding:10px 0 0}h1{font:normal 30pt/1.07 Georgia,serif;letter-spacing:-1px;margin:25px 0 16px}h2{font-size:14pt;margin:22px 0 6px}p{margin:5px 0 12px;color:#354948}aside{padding:16px 19px;background:#e1f0e9;border-left:4px solid #166554;margin:14px 0 18px;font-size:12pt}table{border-collapse:collapse;width:100%;font-size:10pt;margin:12px 0}td,th{padding:9px 8px;border-bottom:1px solid #cdded8;text-align:left}th{background:#163f3b;color:white}a{color:#085847}small{display:block;font-size:9.5pt;color:#4d6360;line-height:1.5}"""
repo = "https://github.com/susayold/basel-iii"
live = "https://susayold.github.io/basel-iii/"


def page(k, title, content):
    return f'<section><header><span>BASEL VIỆT NAM &nbsp; / &nbsp; {k}</span><span>30 SEP 2026 &nbsp; · &nbsp; V2</span></header><h1>{title}</h1>{content}<footer><a href="{live}">Nguyễn Phạm Khôi Nguyên · Capital planning lab</a><a href="{repo}">Source &amp; tests ↗</a></footer></section>'


def table(rows):
    text = "<table>"
    for i, row in enumerate(rows):
        tag = "td" if i else "th"
        text += "<tr>" + "".join(f"<{tag}>{v}</{tag}>" for v in row) + "</tr>"
    return text + "</table>"


paths = [["Adverse scenario", "Year 1", "Year 2", "Year 3"]]
for name, rows in [
    ("15% growth, no injection", a["years"]),
    ("15% growth, funded", a["funded"]),
    ("11% growth, no injection", plan["11"]["years"]),
]:
    paths.append([name] + [f"{float(r['car_pct']):.2f}%" for r in rows])
brief = page(
    "DECISION BRIEF",
    "Can the portfolio sustain 15% annual growth?",
    f"""
<aside>At 15% growth, fund VND {equity/1e9:.2f} billion before year one or reduce growth to 11% a year. The unfunded portfolio misses its internal CAR target in year two.</aside>
<p>Starting CAR is 12.92% on VND 1,029.64 billion of risk-weighted assets. The comparison uses a synthetic performing loan book and unchanged non-customer RWA.</p>
<h2>Capital adequacy ratio by option</h2>{table(paths)}
<p>The binding constraint is year-three CAR. Year two also misses the Tier 1 planning limit. The full injection is VND {equity:,}. At 12% growth without funding at least one threshold fails.</p>
<h2>Would a different loan mix solve the problem?</h2>
<p>At 15% growth, raising the mortgage share of new loans from 40% to 65% cuts the required injection to VND 1.95 billion. A 20% property haircut lifts that need to VND 7.54 billion. This comparison does not measure demand, return or concentration risk.</p>
<h2>What to monitor</h2>
<p>Track new defaults, cures, provision coverage and retained earnings. In a separate sensitivity using base assumptions and 15% growth, 5% annual new default inflow passes, while 6% breaches CAR in year two. This is a grid interval, not an exact threshold.</p>
<small>Planning floors are 7% CET1, 8.5% Tier 1 and 11.5% CAR. The CAR goal is internal. No forecast for VIB or any other named bank is implied. <a href="{live}#plan">Compare full paths ↗</a></small>""",
)
validation = page(
    "VALIDATION",
    "What the checks establish",
    """
<aside>The sample book reconciles across both dates and reproduces the original capital path. Two public VIB figures still require source clarification.</aside>"""
    + table(
        [
            ["Control", "Evidence", "Result"],
            ["Snapshot intake", "994 opening / 1,875 closing facilities", "Pass"],
            [
                "Bad input files",
                "12 exceptions, no capital output",
                "Blocked as intended",
            ],
            ["Loan-level calculation", "S001, C001, H000, R004", "Excel check"],
            ["RWA bridge", "Closing less opening less drivers", "VND 0"],
            ["CSV round trip", "All 558 capital rows identical", "Pass"],
            ["Adverse growth grid", "11% passes, 12% fails", "Expected"],
            ["2021 VIB standalone", "Reported less rebuilt RWA", "−488 bn · review"],
            [
                "2026 H1 VIB standalone",
                "Reported less rebuilt RWA",
                "+267.8715 bn · review",
            ],
        ]
    )
    + f"""
<h2>VIB standalone, December 2021</h2>
<p>Available capital of 28,934 divided by reported RWA of 246,795 gives 11.72%. Rebuilding RWA gives 221,359 + 574 + 12.5 × (2,003 + 25) = 247,283. Using that total gives 11.70%, matching the published ratio to two decimals. Amounts are in VND billions.</p>
<p>The gap exceeds the project tolerance of 14 billion. Preserve both numbers and verify the underlying scope and unrounded amounts before attribution. The public table alone cannot identify the cause.</p>
<h2>Controls and remaining limits</h2>
<p>Tests cover classification boundaries, customer aggregation, missing information, capital constraints and stress outcomes. Coverage excludes shared security, CRM and legal determination of borrower eligibility. This is a same-author exercise.</p>
<small><a href="{live}#banks">Reported source and PDF pages 5–6</a> · <a href="{repo}/actions">Test history</a> · <a href="{live}#proof">Reproduction files</a></small>""",
)
tech = (
    page(
        "METHODS   /   01",
        "From exposure to capital",
        """
<aside>Keep reported disclosures separate from synthetic facility calculations. The two sources answer different questions and never feed one another.</aside>
<h2>1. Accept two complete snapshots</h2>
<p>Use the template headers, integer VND and stable facility and borrower IDs. Declare the entire eligible retail pool and the performing status of every loan. Resolve pending corporate financials. A confirmed absence requires a reason. Review individual errors before rerunning.</p>
<h2>2. Convert commitments and assign risk weights</h2>
<p>Gross E equals principal plus qualifying accrued amounts plus undrawn commitments times CCF. No CRM adjustment is assumed. Apply the risk weight to the non-negative difference between E and specific provisions.</p>"""
        + table(
            [
                ["Segment", "Inputs and controls"],
                ["SME", "Pre-screened eligibility, 85% risk weight"],
                ["Corporate", "Revenue band, leverage, equity and statement status"],
                ["Retail", "Per borrower, before CCF, both pool and absolute tests"],
                ["Housing", "Valuation coverage, repayment source and nominal LTV"],
            ]
        )
        + """
<h2>3. Reconcile movements</h2>
<p>For surviving facilities, multiply the change in net exposure by the opening weight, then multiply the weight change by closing net exposure. Record new exposures and exits separately. Add movements in other RWA to reach the total denominator.</p>
<p>Example S001 in VND million. Gross E is 2,810 + 8 + 700 × 100% = 3,518. Deduct 8 and multiply by 85% to obtain 2,983.5.</p>
<small>V2 applies selected standardized rules from the issued TT14 text. See the mapping workbook for rule status and exclusions. Capital inputs are provided after adjustments.</small>""",
    )
    + page(
        "METHODS   /   02",
        "Three years of capital decisions",
        """
<h2>Projection mechanics</h2>
<p>At each anniversary, move performing balances to default, apply cures and write-offs to opening NPL and originate loans to reach the target balance. Recompute performing RWA. Apply the configured NPL weight to uncovered NPL. Keep other RWA fixed.</p>
<p>Provision expense equals closing minus opening provisions plus allowances used. Pre-provision profit is a margin on average loans. Deduct provision expense, tax on positive profits and assumed dividends. Retained earnings update all three capital numerators.</p>
<h2>Adverse assumptions</h2>"""
        + table(
            [
                ["Annual rate", "Year 1", "Year 2", "Year 3"],
                ["New defaults", "3%", "4.5%", "3.5%"],
                ["Cures", "15%", "15%", "20%"],
                ["Write-offs", "10%", "10%", "10%"],
                ["NPL coverage", "60%", "65%", "65%"],
                ["Pre-provision margin", "2.6%", "2.3%", "2.5%"],
                ["Dividend payout", "15%", "10%", "10%"],
            ]
        )
        + """
<h2>Decision and sensitivity</h2>
<p>Test each whole annual growth rate from 0% to 30%. Required equity is the largest positive shortfall across ratios and years, rounded up to VND. The opening injection does not change earnings. Stop displaying unfunded paths at CET1 depletion.</p>
<p>Separately scan 0–10% annual default inflow in one-point increments. Compare three mixes using the adverse path. Revalue every performing home once relative to original appraisal, including new vintages. Never apply a second discount to NPL.</p>
<small>Stress parameters are illustrative. They do not estimate event probabilities. Results depend on fixed profitability assumptions, provision rules, pool composition and exogenous capital inputs.</small>""",
    )
)
with sync_playwright() as w:
    b = w.chromium.launch(channel="msedge" if sys.platform == "win32" else None)
    p = b.new_page()
    for name, content in [
        ("Executive-Summary", brief),
        ("Validation-Report", validation),
        ("Technical-Documentation", tech),
    ]:
        p.set_content(
            f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{name}</title><style>{css}</style><body>{content}</body></html>'
        )
        p.emulate_media(media="print")
        checks = p.locator("footer").evaluate_all(
            "els=>els.map(f=>f.getBoundingClientRect().top-f.previousElementSibling.getBoundingClientRect().bottom)"
        )
        print(name, checks)
        assert min(checks) > 5
        p.pdf(
            path=dest / (name + ".pdf"),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
        )
    b.close()
