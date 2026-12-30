"""India Notice Period Buyout & Tax Comparison Estimator (private, zero data stored).

Helps Indian IT and corporate employees compare notice recovery calculated on Basic salary
versus Gross salary, check daily rates (30-day vs 26-day divisor), understand Indian Form 16
tax implications, and copy a polite HR waiver or new-employer reimbursement email.
"""

from decimal import Decimal, ROUND_HALF_UP

from pages.ctc import format_inr

ZERO = Decimal("0")


def _round(value: Decimal) -> Decimal:
    return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def estimate_notice_buyout(
    *,
    monthly_gross: Decimal,
    monthly_basic: Decimal | None = None,
    contract_days: Decimal = Decimal("90"),
    served_days: Decimal = Decimal("30"),
    calc_basis: str = "basic",
    divisor: int = 30,
) -> dict:
    for val, code in (
        (monthly_gross, "gross"),
        (monthly_basic, "basic"),
        (contract_days, "contract_days"),
        (served_days, "served_days"),
    ):
        if val is not None and not val.is_finite():
            raise ValueError(code)
    if monthly_gross is None or monthly_gross <= 0 or monthly_gross > Decimal("10000000"):
        raise ValueError("gross")
    used_basic_guess = monthly_basic is None
    if monthly_basic is None:
        monthly_basic = _round(monthly_gross * Decimal("0.50"))
    elif monthly_basic <= 0 or monthly_basic > monthly_gross:
        raise ValueError("basic")

    if contract_days <= 0 or contract_days > 180:
        raise ValueError("contract_days")
    if served_days < 0 or served_days > contract_days:
        raise ValueError("served_days")

    if calc_basis not in ("basic", "gross"):
        calc_basis = "basic"
    if divisor not in (26, 30):
        divisor = 30

    shortfall_days = int(_round(contract_days - served_days))
    div_dec = Decimal(divisor)

    per_day_basic = monthly_basic / div_dec
    per_day_gross = monthly_gross / div_dec

    basic_buyout = _round(per_day_basic * Decimal(shortfall_days))
    gross_buyout = _round(per_day_gross * Decimal(shortfall_days))
    selected_buyout = basic_buyout if calc_basis == "basic" else gross_buyout
    per_day_selected = _round(per_day_basic if calc_basis == "basic" else per_day_gross)
    difference = max(ZERO, gross_buyout - basic_buyout)

    # Approximate GST mention note: CBIC circular (No. 178/10/2022-GST) clarified that
    # notice pay recovery from employees is NOT subject to 18% GST!
    return {
        "monthly_gross": format_inr(_round(monthly_gross)),
        "monthly_basic": format_inr(_round(monthly_basic)),
        "used_basic_guess": used_basic_guess,
        "contract_days": int(_round(contract_days)),
        "served_days": int(_round(served_days)),
        "shortfall_days": shortfall_days,
        "calc_basis": calc_basis,
        "divisor": divisor,
        "per_day_selected": format_inr(per_day_selected),
        "per_day_basic": format_inr(_round(per_day_basic)),
        "per_day_gross": format_inr(_round(per_day_gross)),
        "basic_buyout": format_inr(basic_buyout),
        "gross_buyout": format_inr(gross_buyout),
        "selected_buyout": format_inr(selected_buyout),
        "selected_buyout_raw": int(selected_buyout),
        "difference": format_inr(difference),
    }
