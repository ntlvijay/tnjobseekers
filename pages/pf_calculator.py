"""India EPFO PF Withdrawal & Section 192A TDS Tax Estimator (updated for 2026 rules).

Verified regulatory rules reflected (indicative only — not tax or legal advice):
- EPF Scheme, 2026 (following Oct 2025 CBT reforms):
  * 1 to 11 months unemployed: Form 31 unemployment advance up to 75% of PF balance
    (25% minimum balance stays in the account to keep membership active).
  * 12+ continuous months unemployed: Form 19 full 100% final PF settlement.
  * Note: Late-2026 CBT approved rolling back full settlement to 2 months and minimum
    balance to 10%, subject to formal Gazette notification before portal rollout.
  * EPS pension withdrawal (Form 10C) for < 10 years service carries a 36-month wait.
- Income Tax Act Section 192A (amended by Finance Act 2023):
  * Combined continuous service >= 5 years (60 months across transferred UANs): 0% TDS.
  * Taxable withdrawal <= Rs 50,000: 0% TDS.
  * Service < 5 years and withdrawal > Rs 50,000:
      - 0% TDS if PAN linked + valid Form 15G submitted (income below taxable limit).
      - 10% TDS if PAN is linked.
      - 20% TDS if PAN is NOT linked (reduced from 30%/MMR by Finance Act 2023).
- Illustrative 5-year compounding at EPFO's 8.25% p.a. rate (notified for FY 2024-25 & FY 2025-26).
"""

from decimal import Decimal, ROUND_HALF_UP

from pages.ctc import format_inr

ZERO = Decimal("0")
TDS_THRESHOLD = Decimal("50000")
ADVANCE_RATE = Decimal("0.75")
EPFO_INTEREST_5YR_FACTOR = Decimal("1.0825") ** 5


def _round(value: Decimal) -> Decimal:
    return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def estimate_pf_withdrawal(
    *,
    pf_balance: Decimal,
    service_years: Decimal,
    service_months: Decimal = ZERO,
    unemployed_months: int = 1,
    pan_linked: bool = True,
    form_15g: bool = False,
) -> dict:
    for val, code in (
        (pf_balance, "balance"),
        (service_years, "years"),
        (service_months, "months"),
    ):
        if val is None or not val.is_finite():
            raise ValueError(code)
    if pf_balance <= 0 or pf_balance > Decimal("100000000"):
        raise ValueError("balance")
    if service_years < 0 or service_years > 45:
        raise ValueError("years")
    if service_months < 0 or service_months > 11:
        raise ValueError("months")
    # Support 0 (<1 mo), 1 (1-11 mos under EPF Scheme 2026), 12 (12+ mos full settlement)
    if unemployed_months not in (0, 1, 12):
        unemployed_months = 12 if unemployed_months >= 12 else (1 if unemployed_months >= 1 else 0)

    total_service_months = int((service_years * 12) + service_months)
    five_year_exempt = total_service_months >= 60
    eps_10c_note = 6 <= total_service_months < 114

    if unemployed_months == 0:
        claim_type = "wait"
        gross_withdrawal = ZERO
        advance_preview = _round(pf_balance * ADVANCE_RATE)
    elif unemployed_months == 1:
        claim_type = "form31"
        gross_withdrawal = _round(pf_balance * ADVANCE_RATE)
        advance_preview = gross_withdrawal
    else:
        claim_type = "form19"
        gross_withdrawal = _round(pf_balance)
        advance_preview = _round(pf_balance * ADVANCE_RATE)

    if gross_withdrawal <= 0:
        tds_rate = 0
        tds_reason = "wait"
    elif five_year_exempt:
        tds_rate = 0
        tds_reason = "five_years"
    elif gross_withdrawal <= TDS_THRESHOLD:
        tds_rate = 0
        tds_reason = "under_50k"
    elif pan_linked and form_15g:
        tds_rate = 0
        tds_reason = "form_15g"
    elif pan_linked:
        tds_rate = 10
        tds_reason = "pan_10"
    else:
        # Finance Act 2023 reduced non-PAN Section 192A TDS from MMR/30% to 20%
        tds_rate = 20
        tds_reason = "no_pan_20"

    tds_amount = _round(gross_withdrawal * Decimal(tds_rate) / Decimal("100"))
    net_payout = max(ZERO, gross_withdrawal - tds_amount)
    remaining_balance = max(ZERO, _round(pf_balance) - gross_withdrawal)

    projected_5yr = _round(pf_balance * EPFO_INTEREST_5YR_FACTOR)
    extra_interest_5yr = max(ZERO, projected_5yr - _round(pf_balance))

    return {
        "pf_balance": format_inr(_round(pf_balance)),
        "total_service_years": total_service_months // 12,
        "total_service_months_rem": total_service_months % 12,
        "total_service_months": total_service_months,
        "five_year_exempt": five_year_exempt,
        "unemployed_months": unemployed_months,
        "claim_type": claim_type,
        "eps_10c_note": eps_10c_note,
        "pan_linked": pan_linked,
        "form_15g": form_15g,
        "gross_withdrawal": format_inr(gross_withdrawal),
        "gross_withdrawal_raw": int(gross_withdrawal),
        "advance_preview": format_inr(advance_preview),
        "tds_rate": tds_rate,
        "tds_reason": tds_reason,
        "tds_amount": format_inr(tds_amount),
        "net_payout": format_inr(net_payout),
        "remaining_balance": format_inr(remaining_balance),
        "projected_5yr": format_inr(projected_5yr),
        "extra_interest_5yr": format_inr(extra_interest_5yr),
    }
