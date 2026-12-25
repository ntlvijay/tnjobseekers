"""India EPFO PF Withdrawal & Section 192A TDS Tax Estimator (private, zero data stored).

Rules reflected (indicative only — not tax or legal advice):
- 1 month unemployed: Form 31 unemployment advance up to 75% of PF balance.
- 2+ months unemployed: Form 19 full PF withdrawal (100%) + Form 10C EPS pension option
  if combined service is between 6 months and 9.5 years (114 months).
- Income Tax Act Section 192A:
  - Combined continuous service >= 5 years (60 months across transferred UAN accounts): 0% TDS.
  - Withdrawal <= Rs 50,000: 0% TDS.
  - Service < 5 years and withdrawal > Rs 50,000:
      * 0% TDS if PAN linked + eligible Form 15G submitted (total annual income below exemption).
      * 10% TDS if PAN is linked.
      * 30% TDS (maximum marginal rate) if PAN is NOT linked.
- Illustrative 5-year compounding at 8.25% p.a. EPFO interest rate if transferred instead.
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
    unemployed_months: int = 2,
    pan_linked: bool = True,
    form_15g: bool = False,
) -> dict:
    if pf_balance <= 0 or pf_balance > Decimal("100000000"):
        raise ValueError("balance")
    if service_years < 0 or service_years > 45:
        raise ValueError("years")
    if service_months < 0 or service_months > 11:
        raise ValueError("months")
    if unemployed_months not in (0, 1, 2):
        unemployed_months = 2

    total_service_months = int((service_years * 12) + service_months)
    five_year_exempt = total_service_months >= 60
    eps_10c_eligible = unemployed_months >= 2 and 6 <= total_service_months < 114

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
        tds_rate = 30
        tds_reason = "no_pan_30"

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
        "eps_10c_eligible": eps_10c_eligible,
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
