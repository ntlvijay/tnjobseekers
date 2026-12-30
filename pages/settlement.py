"""India Final Settlement, Gratuity & Savings Estimator (Four Labour Codes effective Nov 2025).

Indicative estimate only — not legal, tax, or payroll advice.
"""

from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from pages.ctc import format_inr, parse_money

BASIC_FALLBACK_RATIO = Decimal("0.50")
MONTH_DAYS = Decimal("30")
GRATUITY_DIVISOR = Decimal("26")
GRATUITY_FACTOR = Decimal("15")
GRATUITY_CAP = Decimal("2000000")
MAX_MONTHLY = Decimal("10000000")
MAX_SAVINGS = Decimal("500000000")
RUPEE = Decimal("1")

MONTH_NAMES_EN = (
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)
MONTH_NAMES_TA = (
    "ஜன", "பிப்", "மார்", "ஏப்", "மே", "ஜூன்",
    "ஜூலை", "ஆக", "செப்", "அக்", "நவ", "டிச",
)


def _rupees(amount):
    return amount.quantize(RUPEE, rounding=ROUND_HALF_UP)


def _round_gratuity_years(years_dec):
    """Under the Code on Social Security, 2020 (Section 53), >6 months rounds up."""
    whole = int(years_dec)
    frac = years_dec - Decimal(whole)
    if frac > Decimal("0.5"):
        return whole + 1
    return whole


def _add_months(start, whole_months):
    idx = (start.month - 1) + whole_months
    year = start.year + idx // 12
    month = idx % 12 + 1
    return year, month


def _runway_end_label(months_dec, lang="en", today=None):
    today = today or date.today()
    capped = min(int(months_dec), 120)
    year, month = _add_months(today, capped)
    names = MONTH_NAMES_TA if lang == "ta" else MONTH_NAMES_EN
    suffix = "+" if months_dec > Decimal("120") else ""
    return f"{names[month - 1]} {year}{suffix}"


def parse_decimal_field(raw, default=None):
    text = str(raw or "").strip()
    if not text:
        return default
    val = parse_money(text)
    if val is None:
        raise InvalidOperation
    return val


def estimate_settlement(
    monthly_gross,
    monthly_basic=None,
    years=Decimal("0"),
    notice_days=Decimal("30"),
    leave_days=Decimal("0"),
    monthly_expenses=None,
    savings=None,
    fixed_term=False,
    lang="en",
    today=None,
):
    """Compute rough final settlement, gratuity, retrenchment benchmark, and savings buffer."""
    for val, code in (
        (monthly_gross, "gross"),
        (monthly_basic, "basic"),
        (years, "years"),
        (notice_days, "notice"),
        (leave_days, "leave"),
        (savings, "savings"),
        (monthly_expenses, "expenses"),
    ):
        if val is not None and not val.is_finite():
            raise ValueError(code)
    if monthly_gross is None or monthly_gross <= 0 or monthly_gross > MAX_MONTHLY:
        raise ValueError("gross")

    used_basic_guess = monthly_basic is None
    if used_basic_guess:
        monthly_basic = _rupees(monthly_gross * BASIC_FALLBACK_RATIO)
    elif monthly_basic <= 0 or monthly_basic > monthly_gross:
        raise ValueError("basic")

    if years is None:
        years = Decimal("0")
    if years < 0 or years > Decimal("50"):
        raise ValueError("years")

    if notice_days is None:
        notice_days = Decimal("0")
    if notice_days < 0 or notice_days > Decimal("180"):
        raise ValueError("notice")

    if leave_days is None:
        leave_days = Decimal("0")
    if leave_days < 0 or leave_days > Decimal("300"):
        raise ValueError("leave")

    if savings is not None and (savings < 0 or savings > MAX_SAVINGS):
        raise ValueError("savings")
    if monthly_expenses is not None and (monthly_expenses < 0 or monthly_expenses > MAX_MONTHLY):
        raise ValueError("expenses")

    notice_pay = _rupees((monthly_gross / MONTH_DAYS) * notice_days)
    leave_pay = _rupees((monthly_basic / MONTH_DAYS) * leave_days)

    # Gratuity eligibility: >= 4.6 yrs (~4 yrs 240 days) for regular, >= 1 yr for fixed-term.
    gratuity_eligible = (years >= Decimal("1")) if fixed_term else (years >= Decimal("4.6"))
    gratuity_years = _round_gratuity_years(years) if gratuity_eligible else 0
    raw_gratuity = _rupees((GRATUITY_FACTOR / GRATUITY_DIVISOR) * monthly_basic * Decimal(gratuity_years))
    gratuity_capped = raw_gratuity > GRATUITY_CAP
    gratuity = min(raw_gratuity, GRATUITY_CAP) if gratuity_eligible else Decimal("0")

    # Statutory retrenchment benchmark for qualifying 'workers' (>= 1 yr service): 15 days avg pay/yr.
    retrenchment_years = _round_gratuity_years(years) if years >= Decimal("1") else 0
    retrenchment_benchmark = _rupees((Decimal("15") / MONTH_DAYS) * monthly_gross * Decimal(retrenchment_years))

    total_fnf = notice_pay + leave_pay + gratuity
    near_gratuity_cliff = (not fixed_term) and (Decimal("4.0") <= years < Decimal("4.6"))

    # Breakdown bar percentages (pure CSS visual, clamped to sum to 100).
    if total_fnf > 0:
        pct_notice = min(100, int((notice_pay * 100 / total_fnf).quantize(RUPEE, rounding=ROUND_HALF_UP)))
        pct_leave = min(100 - pct_notice, int((leave_pay * 100 / total_fnf).quantize(RUPEE, rounding=ROUND_HALF_UP)))
        pct_gratuity = max(0, 100 - pct_notice - pct_leave)
    else:
        pct_notice = pct_leave = pct_gratuity = 0

    runway = None
    if monthly_expenses and monthly_expenses > 0:
        savings_val = savings or Decimal("0")
        total_pool = savings_val + total_fnf
        months_dec = (total_pool / monthly_expenses).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        if months_dec < Decimal("2"):
            level = "critical"
        elif months_dec < Decimal("4"):
            level = "caution"
        else:
            level = "steady"
        runway = {
            "total_pool": format_inr(total_pool),
            "total_pool_raw": int(total_pool),
            "monthly_expenses": format_inr(monthly_expenses),
            "monthly_expenses_raw": int(monthly_expenses),
            "savings": format_inr(savings_val),
            "months": str(months_dec),
            "months_pct": min(100, int((months_dec / Decimal("6")) * 100)),
            "end_label": _runway_end_label(months_dec, lang=lang, today=today),
            "level": level,
        }

    return {
        "monthly_gross": format_inr(monthly_gross),
        "monthly_basic": format_inr(monthly_basic),
        "used_basic_guess": used_basic_guess,
        "years": str(years),
        "notice_days": int(notice_days),
        "leave_days": int(leave_days),
        "notice_pay": format_inr(notice_pay),
        "leave_pay": format_inr(leave_pay),
        "gratuity": format_inr(gratuity),
        "gratuity_eligible": gratuity_eligible,
        "gratuity_capped": gratuity_capped,
        "near_gratuity_cliff": near_gratuity_cliff,
        "retrenchment_benchmark": format_inr(retrenchment_benchmark),
        "retrenchment_eligible": retrenchment_years > 0,
        "total_fnf": format_inr(total_fnf),
        "total_fnf_raw": int(total_fnf),
        "pct_notice": pct_notice,
        "pct_leave": pct_leave,
        "pct_gratuity": pct_gratuity,
        "fixed_term": fixed_term,
        "runway": runway,
    }
