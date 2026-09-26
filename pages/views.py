from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from listings.choices import Category, District
from seekers.models import JobRequest
from seekers.views import POSTED_CHOICES
from pages.language import LANG_COOKIE, current_lang, safe_next


def home(request):
    posts = list(
        JobRequest.objects.select_related("author")
        .annotate(comment_count=Count("comments"))
        .order_by("-created_at", "-pk")[:10]
    )
    return render(
        request,
        "pages/home.html",
        {
            "posts": posts,
            "districts": District.choices,
            "categories": Category.choices,
            "posted_choices": POSTED_CHOICES,
            "selected_district": "",
            "selected_category": "",
            "selected_posted": "",
        },
    )


def about(request):
    return render(request, "pages/about.html")


def disclaimer(request):
    return render(request, "pages/disclaimer.html")


def privacy(request):
    return render(request, "pages/privacy.html")


def ctc(request):
    context = {
        "ctc_input": request.GET.get("ctc", ""),
        "pf_input": request.GET.get("pf", "12"),
        "result": None,
        "error": "",
    }
    if "ctc" in request.GET:
        try:
            monthly = Decimal(request.GET.get("ctc") or "")
            pf_raw = request.GET.get("pf")
            pf = Decimal(pf_raw if pf_raw not in (None, "") else "12")
        except (InvalidOperation, ValueError):
            context["error"] = _ctc_error(request, "number")
        else:
            if monthly <= 0 or monthly > Decimal("10000000"):
                context["error"] = _ctc_error(request, "amount")
            elif pf < 0 or pf > Decimal("40"):
                context["error"] = _ctc_error(request, "pf")
            else:
                # Rough only: treat 40% of monthly CTC as basic, capped at the ₹15,000 PF wage ceiling.
                basic_guess = min(monthly * Decimal("0.40"), Decimal("15000"))
                employee_pf = (basic_guess * pf / Decimal("100")).quantize(Decimal("1"))
                in_hand = (monthly - employee_pf).quantize(Decimal("1"))
                def rupees(amount):
                    return f"{int(amount):,}"

                context["result"] = {
                    "monthly": rupees(monthly),
                    "pf_percent": pf,
                    "basic_guess": rupees(basic_guess),
                    "employee_pf": rupees(employee_pf),
                    "in_hand": rupees(in_hand),
                }
    return render(request, "pages/ctc.html", context)


def _ctc_error(request, kind):
    tamil = current_lang(request) == "ta"
    if kind == "number":
        return "சரியான எண்ணை உள்ளிடவும்." if tamil else "Enter a number."
    if kind == "amount":
        return "மாத CTC தொகையைச் சரியாக உள்ளிடவும்." if tamil else "Check the monthly CTC."
    return "PF சதவீதம் 0 முதல் 40 வரை மட்டுமே இருக்க வேண்டும்." if tamil else "PF percent must be from 0 to 40."


def set_lang(request, code):
    if code not in ("en", "ta"):
        code = "en"
    response = redirect(safe_next(request.GET.get("next")))
    response.set_cookie(
        LANG_COOKIE,
        code,
        max_age=60 * 60 * 24 * 365,
        samesite="Lax",
        path="/",
    )
    return response


def resume(request):
    return render(request, "pages/resume.html")


def health(request):
    return HttpResponse("ok", content_type="text/plain")


def ads_txt(request):
    client = (settings.ADSENSE_CLIENT or "").strip()
    pub = "pub-XXX"
    if client.startswith("ca-pub-"):
        pub = "pub-" + client[len("ca-pub-") :]
    elif client.startswith("pub-"):
        pub = client
    body = f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n"
    return HttpResponse(body, content_type="text/plain; charset=utf-8")


def robots_txt(request):
    sitemap_url = request.build_absolute_uri(reverse("sitemap"))
    body = "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            "Disallow: /admin/",
            "Disallow: /accounts/",
            "Disallow: /requests/new/",
            "Disallow: /requests/comments/",
            f"Sitemap: {sitemap_url}",
            "",
        ]
    )
    return HttpResponse(body, content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    entries = []
    static_names = [
        "home",
        "pages:ctc",
        "pages:resume",
        "pages:about",
        "pages:disclaimer",
        "pages:privacy",
        "seekers:list",
    ]
    for name in static_names:
        entries.append({"loc": request.build_absolute_uri(reverse(name)), "lastmod": ""})
    for post in JobRequest.objects.order_by("-updated_at"):
        entries.append(
            {
                "loc": request.build_absolute_uri(post.get_absolute_url()),
                "lastmod": post.updated_at.date().isoformat(),
            }
        )
    return render(
        request,
        "sitemap.xml",
        {"entries": entries},
        content_type="application/xml",
    )
