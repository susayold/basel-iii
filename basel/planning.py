"""Three-year teaching projection for the synthetic TT14 loan book."""

import json
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal as D, ROUND_CEILING

from .engine import ZERO, Exposure, calculate
from .study import new_loans, property_shock

HORIZON = 3
GROWTH_GRID = range(31)
RATES = (
    "new_npl_pct",
    "cure_pct",
    "writeoff_pct",
    "npl_coverage_pct",
    "pre_provision_margin_pct",
    "dividend_payout_pct",
)


def load_config(path):
    config = json.loads(path.read_text(encoding="utf-8"), parse_float=D)
    date.fromisoformat(config["base_date"])
    if "haircut" in config:
        raise ValueError("Use the separate sensitivity grid for housing shocks")
    if (
        type(config["baseline_growth_pct"]) is not int
        or config["baseline_growth_pct"] not in GROWTH_GRID
    ):
        raise ValueError("baseline growth must be on the planning grid")
    mix = config["new_loan_mix_pct"]
    if (
        len(mix) != 3
        or any(type(value) is not int or value < 0 for value in mix)
        or sum(mix) != 100
    ):
        raise ValueError("new-loan mix must have three whole percentages adding to 100")
    if (
        not 0 <= config["tax_pct"] <= 100
        or not 0 <= config["npl_risk_weight_pct"] <= 1250
    ):
        raise ValueError("invalid tax or NPL risk weight")
    if set(config["scenarios"]) != {"base", "adverse", "severe"}:
        raise ValueError("expected base, adverse and severe planning scenarios")
    for name, scenario in config["scenarios"].items():
        for rate in RATES:
            values = scenario[rate]
            if len(values) != HORIZON or any(not 0 <= v <= 100 for v in values):
                raise ValueError(
                    f"{name}: {rate} must contain three percentages in [0, 100]"
                )
        if any(
            cure + writeoff > 100
            for cure, writeoff in zip(scenario["cure_pct"], scenario["writeoff_pct"])
        ):
            raise ValueError(f"{name}: cure and write-off cannot exceed opening NPL")
    return config


@dataclass(frozen=True)
class Loan:
    template: Exposure
    performing: int
    npl: int = 0

    @classmethod
    def open(cls, exposure):
        return cls(exposure, exposure.principal)

    def move(self, default_rate, cure_rate, writeoff_rate):
        default = int(self.performing * default_rate)
        cure = int(self.npl * cure_rate)
        writeoff = int(self.npl * writeoff_rate)
        return (
            Loan(
                self.template,
                self.performing - default + cure,
                self.npl + default - cure - writeoff,
            ),
            default,
            cure,
            writeoff,
        )

    def performing_exposure(self):
        original = self.template
        if self.performing == original.principal:
            return original
        if not self.performing:
            return None

        def scale(amount):
            return amount * self.performing // original.principal

        undrawn = scale(original.undrawn)
        return replace(
            original,
            principal=self.performing,
            accrued=scale(original.accrued),
            undrawn=undrawn,
            commitment=original.commitment if undrawn else "none",
            specific_provision=scale(original.specific_provision),
        )


def income_statement(
    open_provisions, close_provisions, allowance_used, ppop, tax_rate, payout_rate
):
    expense = close_provisions - open_provisions + allowance_used
    pretax = ppop - expense
    tax = max(ZERO, pretax) * tax_rate
    net_income = pretax - tax
    dividends = max(ZERO, net_income) * payout_rate
    return {
        "ppop_vnd": ppop,
        "provision_expense_vnd": expense,
        "pretax_vnd": pretax,
        "tax_vnd": tax,
        "profit_after_tax_vnd": net_income,
        "dividends_vnd": dividends,
        "retained_earnings_vnd": net_income - dividends,
    }


def capital_metrics(capitals, credit_rwa, other_rwa, limits):
    total = credit_rwa + other_rwa
    if total <= 0:
        raise ValueError("total RWA must be positive")
    return {
        "credit_rwa_vnd": credit_rwa,
        "other_rwa_vnd": other_rwa,
        "total_rwa_vnd": total,
        **{f"{key}_capital_vnd": amount for key, amount in capitals.items()},
        **{f"{key}_pct": amount / total * 100 for key, amount in capitals.items()},
        **{
            f"{key}_buffer_vnd": capitals[key] - target * total
            for key, target in limits.items()
        },
    }


def anniversary(day, years):
    # Feb 29 anniversaries fall on the final day of February.
    from calendar import monthrange

    y = day.year + years
    return day.replace(year=y, day=min(day.day, monthrange(y, day.month)[1]))


def project(exposures, capital, limits, config, scenario_name, growth):
    """Project an unfinanced trajectory, keeping accounting balances after a breach."""
    scenario = config["scenarios"][scenario_name]
    tax_rate = D(config["tax_pct"]) / 100
    npl_weight = D(config["npl_risk_weight_pct"]) / 100
    loans = [Loan.open(exposure) for exposure in exposures]
    opening_drawn = sum(loan.performing for loan in loans)
    provision = sum(loan.template.specific_provision for loan in loans)
    npl_provision = 0
    npl = 0
    capital_amounts = capital.capitals()
    other_rwa = capital.other_rwa
    dates = date.fromisoformat(config["base_date"])
    result = []
    for year in range(1, HORIZON + 1):
        rates = {key: D(scenario[key][year - 1]) / 100 for key in RATES}
        defaults = cures = writeoffs = 0
        for i, loan in enumerate(loans):
            loans[i], default, cure, writeoff = loan.move(
                rates["new_npl_pct"], rates["cure_pct"], rates["writeoff_pct"]
            )
            defaults += default
            cures += cure
            writeoffs += writeoff
        target_drawn = opening_drawn * (100 + growth) // 100
        originations = target_drawn - opening_drawn + writeoffs
        sme, retail = (
            originations * share // 100 for share in config["new_loan_mix_pct"][:2]
        )
        loans.extend(
            Loan.open(exposure)
            for exposure in new_loans(
                (sme, retail, originations - sme - retail), prefix=f"PLAN{year}"
            )
        )
        performing_book = [
            exposure
            for loan in loans
            if (exposure := loan.performing_exposure()) is not None
        ]
        performing = sum(exposure.principal for exposure in performing_book)
        close_npl = sum(loan.npl for loan in loans)
        if (
            close_npl != npl + defaults - cures - writeoffs
            or performing + close_npl != target_drawn
        ):
            raise ArithmeticError("projected loan balances fail to reconcile")

        performing_provision = sum(
            exposure.specific_provision for exposure in performing_book
        )
        close_npl_provision = int(close_npl * rates["npl_coverage_pct"])
        close_provision = performing_provision + close_npl_provision
        # Expense recognizes any shortfall when write-offs exceed opening allowances.
        ppop = D(opening_drawn + target_drawn) / 2 * rates["pre_provision_margin_pct"]
        income = income_statement(
            provision,
            close_provision,
            writeoffs,
            ppop,
            tax_rate,
            rates["dividend_payout_pct"],
        )
        # Value performing collateral against its ORIGINAL appraisal each year.
        # Do not compound the shock or apply it to the NPL stock a second time.
        if config.get("haircut"):
            performing_book = property_shock(performing_book, config["haircut"])
        # An exhausted performing bucket is valid after a shock, unlike an
        # empty input snapshot. Its RWA is zero; NPL and other RWA still apply.
        performing_rwa = (
            sum((row.rwa for row in calculate(performing_book)), ZERO)
            if performing_book
            else ZERO
        )
        npl_rwa = (close_npl - close_npl_provision) * npl_weight
        updated_capital = {
            key: amount + income["retained_earnings_vnd"]
            for key, amount in capital_amounts.items()
        }
        result.append(
            {
                "scenario": scenario_name,
                "growth_pct": growth,
                "year": year,
                "date": anniversary(dates, year).isoformat(),
                "opening_drawn_vnd": opening_drawn,
                "originations_vnd": originations,
                "closing_drawn_vnd": target_drawn,
                "performing_vnd": performing,
                "opening_npl_vnd": npl,
                "new_npl_vnd": defaults,
                "cures_vnd": cures,
                "writeoffs_vnd": writeoffs,
                "closing_npl_vnd": close_npl,
                "opening_provision_vnd": provision,
                "opening_npl_provision_vnd": npl_provision,
                "performing_provision_vnd": performing_provision,
                "npl_provision_vnd": close_npl_provision,
                "closing_provision_vnd": close_provision,
                **{
                    f"opening_{key}_capital_vnd": amount
                    for key, amount in capital_amounts.items()
                },
                "equity_issued_vnd": ZERO,
                **income,
                "performing_rwa_vnd": performing_rwa,
                "npl_rwa_vnd": npl_rwa,
                **capital_metrics(
                    updated_capital, performing_rwa + npl_rwa, other_rwa, limits
                ),
            }
        )
        opening_drawn, npl, provision = target_drawn, close_npl, close_provision
        npl_provision, capital_amounts = close_npl_provision, updated_capital
    return result


def test_limits(rows, limits):
    """Annotate thresholds and stop the visible trajectory at depletion of CET1."""
    rated = []
    for row in rows:
        breached = [key for key in limits if row[f"{key}_buffer_vnd"] < 0]
        exhausted = row["cet1_capital_vnd"] <= 0
        rated.append(
            {**row, "breached_limits": ", ".join(breached), "cet1_exhausted": exhausted}
        )
        if exhausted:
            break
    return rated


def fund(rows, limits, amount):
    funded = []
    for row in rows:
        close = {key: row[f"{key}_capital_vnd"] + amount for key in limits}
        opening = {
            f"opening_{key}_capital_vnd": row[f"opening_{key}_capital_vnd"]
            + (amount if row["year"] > 1 else ZERO)
            for key in limits
        }
        funded.append(
            {
                **row,
                **opening,
                "equity_issued_vnd": amount if row["year"] == 1 else ZERO,
                **capital_metrics(
                    close, row["credit_rwa_vnd"], row["other_rwa_vnd"], limits
                ),
            }
        )
    return test_limits(funded, limits)


def decision(raw, limits, best_growth):
    buffer, year, key = min(
        (row[f"{key}_buffer_vnd"], row["year"], key) for row in raw for key in limits
    )
    needed = max(ZERO, -buffer).to_integral_value(rounding=ROUND_CEILING)
    years = test_limits(raw, limits)
    funded = fund(raw, limits, needed)
    if len(funded) != HORIZON or any(row["breached_limits"] for row in funded):
        raise ArithmeticError(
            "equity action fails to cover the three planning thresholds"
        )
    return {
        "years": years,
        "funded": funded,
        "equity_vnd": needed,
        "binding_year": year,
        "binding_ratio": key,
        "first_car_breach": next(
            (row["year"] for row in years if row["car_buffer_vnd"] < 0), None
        ),
        "first_breach": next(
            (row["year"] for row in years if row["breached_limits"]), None
        ),
        "maximum_growth_pct": best_growth,
    }


def build_plan(exposures, capital, snapshot, limits, config):
    opening = {
        "date": config["base_date"],
        "closing_drawn_vnd": snapshot["drawn"],
        "closing_npl_vnd": 0,
        "closing_provision_vnd": sum(
            exposure.specific_provision for exposure in exposures
        ),
        **capital_metrics(
            capital.capitals(), snapshot["customer_rwa"], capital.other_rwa, limits
        ),
    }
    if opening["total_rwa_vnd"] != snapshot["total_rwa"] or opening[
        "closing_drawn_vnd"
    ] != sum(e.principal for e in exposures):
        raise ArithmeticError("Opening book does not match closing snapshot")
    choices = {}
    for name in config["scenarios"]:
        raw = {
            growth: project(exposures, capital, limits, config, name, growth)
            for growth in GROWTH_GRID
        }
        best = max(
            (
                growth
                for growth, rows in raw.items()
                if all(row[f"{key}_buffer_vnd"] >= 0 for row in rows for key in limits)
            ),
            default=None,
        )
        choices[name] = {
            growth: decision(rows, limits, best) for growth, rows in raw.items()
        }
    return {
        "opening": opening,
        "limits": limits,
        "assumptions": config,
        "choices": choices,
    }


def export_rows(plan):
    for choices in plan["choices"].values():
        for choice in choices.values():
            for variant, rows in (
                ("unfinanced", choice["years"]),
                ("equity", choice["funded"]),
            ):
                for row in rows:
                    yield {"variant": variant, **row}
