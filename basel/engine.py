"""Selected standardized credit-risk rules under Circular 14/2025/TT-NHNN."""
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal as D
from re import fullmatch

BILLION = 10**9
ZERO = D(0)
CLASSES = {"sme", "corporate", "retail", "residential"}
CCF = {
    "none": (0, ""),
    "cancellable": (10, "10(1)(a)"),
    "credit_card_unused": (10, "10(1)(b)"),
    "documentary_lc_le_1y": (20, "10(2)"),
    "documentary_lc_gt_1y": (50, "10(3)(a)"),
    "performance_guarantee": (50, "10(3)(b)"),
    "irrevocable_loan": (100, "10(4)(a)"),
}
LTV_BREAKS = (40, 60, 80, 90, 100)
HOUSE_WEIGHTS = {
    "outside_property": (25, 30, 40, 50, 60, 80),
    "from_property": (30, 40, 50, 70, 80, 100),
}
CORP_WEIGHTS = ((100, 80, 60, 50), (125, 110, 95, 80), (160, 150, 140, 120))


@dataclass(frozen=True)
class Exposure:
    facility_id: str
    obligor_id: str
    segment: str
    principal: int
    accrued: int = 0
    undrawn: int = 0
    commitment: str = "none"
    specific_provision: int = 0
    appraisal: int | None = None
    repayment_source: str | None = None
    revenue: int | None = None
    assets: int | None = None
    borrowings: int | None = None
    equity: int | None = None
    unavailable_reason: str = ""

    def __post_init__(self):
        for name in ("facility_id", "obligor_id"):
            if not fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}", getattr(self, name)):
                raise ValueError(f"{name}: expected an alphanumeric-leading ID of at most 64 characters")
        if self.segment not in CLASSES or self.commitment not in CCF:
            raise ValueError(f"{self.facility_id}: unsupported segment or commitment")
        for name in ("principal", "accrued", "undrawn", "specific_provision"):
            value = getattr(self, name)
            if type(value) is not int or value < 0:
                raise ValueError(f"{self.facility_id}: {name} must be nonnegative integer VND")
        if bool(self.undrawn) != (self.commitment != "none"):
            raise ValueError(f"{self.facility_id}: undrawn balance and commitment do not match")
        if not (self.principal or self.accrued or self.undrawn):
            raise ValueError(f"{self.facility_id}: remove closed or zero-exposure rows")
        if self.segment == "residential":
            if type(self.appraisal) is not int or self.appraisal <= 0 or self.repayment_source not in HOUSE_WEIGHTS:
                raise ValueError(f"{self.facility_id}: appraisal and repayment source required")
        elif self.appraisal is not None or self.repayment_source is not None:
            raise ValueError(f"{self.facility_id}: property fields are residential-only")
        financials = (self.revenue, self.assets, self.borrowings, self.equity)
        if self.segment == "corporate" and all(v is None for v in financials):
            if not self.unavailable_reason.strip():
                raise ValueError("confirm missing statements explicitly")
        elif self.unavailable_reason:
            raise ValueError("unavailable reason only for confirmed absent corporate accounts")
        if self.segment == "corporate" and not all(v is None for v in financials):
            if not all(type(v) is int for v in financials):
                raise ValueError(f"{self.facility_id}: use all four financials or an explicitly unavailable set")
            if self.revenue < 0 or self.assets <= 0 or self.borrowings < 0:
                raise ValueError(f"{self.facility_id}: invalid corporate financials")
        elif self.segment != "corporate" and any(v is not None for v in financials):
            raise ValueError(f"{self.facility_id}: matrix fields are corporate-only")

    @property
    def nominal(self):
        return self.principal + self.undrawn


@dataclass(frozen=True)
class Row:
    exposure: Exposure
    rwa: D
    gross: D
    net: D
    ccf: int
    ccf_rule: str
    weight: int
    weight_rule: str
    ltv_pct: D | None = None


def corporate_weight(exposure):
    if exposure.equity is None or exposure.equity <= 0:
        return 200, "19(2)(b)"
    revenue_band = (
        bisect_right((100 * BILLION, 400 * BILLION), exposure.revenue)
        + (exposure.revenue > 1500 * BILLION)
    )
    leverage_band = 0 if exposure.borrowings * 4 < exposure.assets else (
        1 if exposure.borrowings * 2 <= exposure.assets else 2
    )
    return CORP_WEIGHTS[leverage_band][revenue_band], "19(2)(a)"


def residential_weight(exposure, gross):
    # Article 16(5): nominal principal and commitment, not CCF exposure or provisions.
    ltv_pct = D(exposure.nominal * 100) / exposure.appraisal
    if exposure.appraisal < gross:
        return 100, "16(2)(b)(ii); 17(5)(a)", ltv_pct
    band = sum(exposure.nominal * 100 >= bound * exposure.appraisal for bound in LTV_BREAKS)
    subclause = "a" if exposure.repayment_source == "outside_property" else "b"
    return HOUSE_WEIGHTS[exposure.repayment_source][band], f"17(2)({subclause})", ltv_pct


def calculate(exposures):
    """Process a snapshot only after checking the declared complete retail pool."""
    exposures = tuple(exposures)
    if not exposures or len({e.facility_id for e in exposures}) != len(exposures):
        raise ValueError("snapshot must contain unique facility IDs")
    retail_nominals = Counter()
    retail_obligors_with_other_exposures = set()
    for e in exposures:
        if e.segment == "retail":
            retail_nominals[e.obligor_id] += e.nominal
        else:
            retail_obligors_with_other_exposures.add(e.obligor_id)
    pool = sum(retail_nominals.values())
    for obligor, amount in retail_nominals.items():
        if obligor in retail_obligors_with_other_exposures:
            raise ValueError(f"{obligor}: mixed retail/other exposure needs manual classification")
        if not amount or amount > 8 * BILLION or amount * 500 > pool:
            raise ValueError(f"{obligor}: fails Article 21 retail test; reclassify outside this model")

    rows = []
    for e in exposures:
        ccf, ccf_rule = CCF[e.commitment]
        gross = D(e.principal + e.accrued) + D(e.undrawn * ccf) / 100
        net = max(ZERO, gross - e.specific_provision)
        ltv = None
        if e.segment == "residential":
            weight, rule, ltv = residential_weight(e, gross)
        elif e.segment == "corporate":
            weight, rule = corporate_weight(e)
        elif e.segment == "sme":
            weight, rule = 85, "19(1)"
        else:
            weight, rule = 75, "21(1)-(2)"
        rows.append(Row(e, net * weight / 100, gross, net, ccf, ccf_rule, weight, rule, ltv))
    return rows


MINIMA = {"cet1": D(".045"), "tier1": D(".06"), "car": D(".08")}


@dataclass(frozen=True)
class Capital:
    """Exogenous net capital inputs and separate non-customer RWA components."""
    cet1: D
    tier1: D
    own_funds: D
    operational_charge: D
    market_charge: D
    other_credit_rwa: D
    counterparty_rwa: D

    def __post_init__(self):
        for name, value in vars(self).items():
            if not isinstance(value, D) or not value.is_finite() or value < 0:
                raise ValueError(f"{name}: expected finite nonnegative Decimal VND")
        if not 0 <= self.cet1 <= self.tier1 <= self.own_funds:
            raise ValueError("expected CET1 ≤ Tier 1 ≤ own funds")

    @property
    def other_rwa(self):
        return self.other_credit_rwa + self.counterparty_rwa + D("12.5") * (
            self.operational_charge + self.market_charge
        )

    def ratios(self, customer_rwa):
        denominator = customer_rwa + self.other_rwa
        if denominator <= 0:
            raise ValueError("CAR denominator must be positive")
        return {k: v / denominator for k, v in self.capitals().items()}

    def capitals(self):
        return {"cet1": self.cet1, "tier1": self.tier1, "car": self.own_funds}


def planning_limits(internal_car, adoption_year):
    """Article 5 base plus chosen CCB phase, compared with a separate CAR target."""
    if not 0 < internal_car < 1 or type(adoption_year) is not int or adoption_year < 1:
        raise ValueError("expected a CAR target in (0,1) and adoption year ≥ 1")
    ccb = D(".00625") * min(adoption_year, 4)
    limits = {k: v + ccb for k, v in MINIMA.items()}
    limits["car"] = max(internal_car, limits["car"])
    return limits
