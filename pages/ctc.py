"""India CTC in-hand estimate (Code on Wages 50% wage rule & Sept 2026 Rs 25,000 EPFO ceiling).

Indicative estimate only — not tax or payroll advice.
"""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

BASIC_SHARE = Decimal("0.50")
# Gazette Notification S.O. 5109(E) (effective Sept 17, 2026) hiked EPFO wage ceiling from Rs 15,000 to Rs 25,000.
PF_WAGE_CEILING = Decimal("25000")
DEFAULT_PF = Decimal("12")
MAX_ANNUAL = Decimal("100000000")
MONTHLY_HINT_BELOW = Decimal("100000")
RUPEE = Decimal("1")


def parse_money(raw):
    text = str(raw or "").strip().replace(",", "").replace("₹", "").replace(" ", "")
    if text in {"", ".", "-"}:
        return None
    val = Decimal(text)
    if not val.is_finite():
        raise InvalidOperation("non-finite amount")
    return val


def _rupees(amount):
    return amount.quantize(RUPEE, rounding=ROUND_HALF_UP)


def format_inr(amount):
    digits = str(int(_rupees(amount)))
    sign = ""
    if digits.startswith("-"):
        sign, digits = "-", digits[1:]
    if len(digits) <= 3:
        return sign + digits
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.append(head[-2:])
        head = head[:-2]
    if head:
        groups.append(head)
    return sign + ",".join(reversed(groups)) + "," + tail


def estimate_annual_ctc(annual, fixed=None, variable=None, pf_percent=DEFAULT_PF):
    """Return a breakdown dict, or raise ValueError with a short error code."""
    for val, code in (
        (annual, "number"),
        (fixed, "split"),
        (variable, "split"),
        (pf_percent, "pf"),
    ):
        if val is not None and not val.is_finite():
            raise ValueError(code)
    if annual is None and (fixed is not None or variable is not None):
        annual = (fixed or Decimal("0")) + (variable or Decimal("0"))
    if annual is None:
        raise ValueError("number")
    if annual <= 0 or annual > MAX_ANNUAL:
        raise ValueError("amount")
    if pf_percent is None:
        pf_percent = DEFAULT_PF
    if pf_percent < 0 or pf_percent > Decimal("40"):
        raise ValueError("pf")

    has_fixed = fixed is not None
    has_variable = variable is not None
    if not has_fixed and not has_variable:
        fixed = annual
        variable = Decimal("0")
    elif has_fixed and not has_variable:
        if fixed < 0 or fixed > annual:
            raise ValueError("split")
        variable = annual - fixed
    elif has_variable and not has_fixed:
        if variable < 0 or variable > annual:
            raise ValueError("split")
        fixed = annual - variable
    else:
        if fixed < 0 or variable < 0:
            raise ValueError("split")
        if abs(fixed + variable - annual) > RUPEE:
            raise ValueError("split")
        variable = annual - fixed

    monthly_fixed = (fixed / 12).quantize(Decimal("0.01"))
    basic = min(monthly_fixed * BASIC_SHARE, PF_WAGE_CEILING)
    employee_pf = _rupees(basic * pf_percent / Decimal("100"))
    monthly_in_hand = _rupees(monthly_fixed - employee_pf)
    annual_fixed_in_hand = monthly_in_hand * 12
    return {
        "annual": _rupees(annual),
        "fixed": _rupees(fixed),
        "variable": _rupees(variable),
        "monthly_fixed": _rupees(monthly_fixed),
        "pf_percent": pf_percent,
        "basic_guess": _rupees(basic),
        "employee_pf": employee_pf,
        "monthly_in_hand": monthly_in_hand,
        "annual_in_hand": annual_fixed_in_hand,
        "annual_in_hand_with_variable": annual_fixed_in_hand + _rupees(variable),
        "looks_monthly": _rupees(annual) < MONTHLY_HINT_BELOW,
    }
