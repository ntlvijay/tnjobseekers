from decimal import InvalidOperation

from django.conf import settings
from django.contrib import messages
from django.db.models import Count
from django.http import HttpResponse, HttpResponseNotFound
from django.shortcuts import redirect, render
from django.urls import reverse

from listings.choices import Category, District
from moderation.ratelimit import allow_rate
from pages.forms import FeedbackForm
from seekers.models import JobRequest
from seekers.views import POSTED_CHOICES
from pages.ctc import estimate_annual_ctc, format_inr, parse_money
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
            "search_q": "",
        },
    )


def about(request):
    initial = {}
    if request.user.is_authenticated:
        initial = {
            "name": (request.user.first_name or "").strip(),
            "email": request.user.email or "",
        }
    form = FeedbackForm(request.POST or None, initial=initial)
    if request.method == "POST":
        if form.is_valid():
            if form.cleaned_data.get("website"):
                messages.success(request, _feedback_thanks(request))
                return redirect(_about_url(request))
            if not allow_rate(request, "feedback"):
                form.add_error(
                    None,
                    "பல முறை முயன்றீர்கள். ஒரு நிமிடம் கழித்து மீண்டும் முயல்க."
                    if current_lang(request) == "ta"
                    else "Too many attempts. Wait a minute and try again.",
                )
            else:
                note = form.save(commit=False)
                if request.user.is_authenticated:
                    note.author = request.user
                note.save()
                messages.success(request, _feedback_thanks(request))
                return redirect(_about_url(request))
    return render(request, "pages/about.html", {"form": form})


def _about_url(request):
    url = reverse("pages:about")
    if current_lang(request) == "ta":
        return f"{url}?lang=ta"
    return url


def _feedback_thanks(request):
    if current_lang(request) == "ta":
        return "நன்றி. பணியாளர்கள் மட்டும் இதைப் பார்ப்பார்கள்."
    return "Thanks. Staff will read this. It is not public."


def disclaimer(request):
    return render(request, "pages/disclaimer.html")


def privacy(request):
    return render(request, "pages/privacy.html")


def ctc(request):
    context = {
        "ctc_input": request.GET.get("ctc", ""),
        "fixed_input": request.GET.get("fixed", ""),
        "variable_input": request.GET.get("variable", ""),
        "pf_input": request.GET.get("pf", "12"),
        "result": None,
        "error": "",
    }
    if "ctc" in request.GET:
        try:
            annual = parse_money(request.GET.get("ctc"))
            fixed = parse_money(request.GET.get("fixed"))
            variable = parse_money(request.GET.get("variable"))
            pf_raw = request.GET.get("pf")
            pf = parse_money(pf_raw if pf_raw not in (None, "") else "12")
            if pf_raw not in (None, "") and pf is None:
                raise InvalidOperation
            breakdown = estimate_annual_ctc(annual, fixed, variable, pf)
        except (InvalidOperation, ValueError) as exc:
            kind = str(exc) if str(exc) in {"number", "amount", "pf", "split"} else "number"
            context["error"] = _ctc_error(request, kind)
        else:
            context["result"] = {
                "annual": format_inr(breakdown["annual"]),
                "fixed": format_inr(breakdown["fixed"]),
                "variable": format_inr(breakdown["variable"]),
                "monthly_fixed": format_inr(breakdown["monthly_fixed"]),
                "pf_percent": breakdown["pf_percent"],
                "basic_guess": format_inr(breakdown["basic_guess"]),
                "employee_pf": format_inr(breakdown["employee_pf"]),
                "monthly_in_hand": format_inr(breakdown["monthly_in_hand"]),
                "annual_in_hand": format_inr(breakdown["annual_in_hand"]),
                "annual_in_hand_with_variable": format_inr(
                    breakdown["annual_in_hand_with_variable"]
                ),
                "has_variable": breakdown["variable"] > 0,
                "looks_monthly": breakdown["looks_monthly"],
            }
    return render(request, "pages/ctc.html", context)


def _ctc_error(request, kind):
    tamil = current_lang(request) == "ta"
    if kind == "number":
        return "சரியான எண்ணை உள்ளிடவும்." if tamil else "Enter a number."
    if kind == "amount":
        return (
            "ஆண்டு CTC தொகையைச் சரியாக உள்ளிடவும்."
            if tamil
            else "Check the annual CTC."
        )
    if kind == "split":
        return (
            "நிலையான ஊதியம் + மாறும் ஊதியம் ஆண்டு CTC-க்குச் சமமாக இருக்க வேண்டும்."
            if tamil
            else "Fixed plus variable should equal annual CTC."
        )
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


def feed_page(request):
    posts = list(
        JobRequest.objects.select_related("author")
        .annotate(comment_count=Count("comments"))
        .order_by("-created_at", "-pk")[:40]
    )
    return render(request, "pages/feed.html", {"posts": posts})


def health(request):
    return HttpResponse("ok", content_type="text/plain")


def ads_txt(request):
    client = (settings.ADSENSE_CLIENT or "").strip()
    if client.startswith("ca-pub-"):
        pub = "pub-" + client[len("ca-pub-") :]
    elif client.startswith("pub-"):
        pub = client
    else:
        return HttpResponseNotFound("Not found.\n")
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
            "Disallow: /*/edit/",
            "Disallow: /*/delete/",
            "Disallow: /*/report/",
            "Disallow: /*/thread/",
            "Disallow: /*/typing/",
            "Disallow: /health/",
            "Disallow: /lang/",
            f"Sitemap: {sitemap_url}",
            "",
        ]
    )
    return HttpResponse(body, content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    from pages.seo import sitemap_pairs

    return render(
        request,
        "sitemap.xml",
        {"entries": sitemap_pairs(request)},
        content_type="application/xml",
    )
