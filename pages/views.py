from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.contrib import messages
from django.db.models import Count
from django.http import Http404, HttpResponse, HttpResponseNotFound
from django.shortcuts import redirect, render
from django.urls import reverse
from xml.sax.saxutils import escape

from listings.choices import Category, District
from moderation.ratelimit import allow_rate
from pages.districts_data import (
    FEATURED_DISTRICT_SLUGS,
    all_districts,
    district_label,
    get_district_info,
)
from pages.forms import FeedbackForm
from pages.guides import GUIDES, get_guide, guide_desc, guide_title
from pages.layoff_data import (
    CHECKLIST_PHASES,
    COPY_SCRIPTS,
    HR_DECODER_ITEMS,
    LAYOFF_GUIDES,
    get_layoff_guide,
)
from pages.layoff_news_data import (
    LAYOFF_NEWS,
    NEWS_CATEGORIES,
    format_news_date,
    get_layoff_news,
)
from pages.scam_check import SAMPLE_SCAMS, analyze_message
from pages.seo import breadcrumb_ld, dumps_ld, faq_ld, tool_ld
from pages.settlement import estimate_settlement, parse_decimal_field
from pages.share import share_payload
from seekers.models import JobRequest, LayoffStory
from seekers.views import POSTED_CHOICES
from pages.ctc import estimate_annual_ctc, format_inr, parse_money
from pages.language import LANG_COOKIE, current_lang, safe_next


def home(request):
    lang = current_lang(request)
    posts = list(
        JobRequest.objects.select_related("author")
        .annotate(comment_count=Count("comments"))
        .order_by("-created_at", "-pk")[:10]
    )
    featured_districts = [
        {"slug": slug, "label": district_label(slug, lang)}
        for slug in FEATURED_DISTRICT_SLUGS
    ]
    latest_news = [
        {
            "slug": item["slug"],
            "company": item["company"],
            "cat": item["cat_ta"] if lang == "ta" else item["cat_en"],
            "title": item["title_ta"] if lang == "ta" else item["title_en"],
            "summary": item["summary_ta"] if lang == "ta" else item["summary_en"],
            "published": item["published"],
            "published_display": format_news_date(item["published"], lang),
            "read_mins": item["read_mins"],
        }
        for item in LAYOFF_NEWS[:3]
    ]
    latest_stories = list(
        LayoffStory.objects.select_related("author")
        .annotate(comment_count=Count("comments", distinct=True))
        .order_by("-created_at", "-pk")[:3]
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
            "selected_situation": "",
            "selected_posted": "",
            "situations": JobRequest.Situation.choices,
            "search_q": "",
            "featured_districts": featured_districts,
            "latest_news": latest_news,
            "latest_stories": latest_stories,
            "share": share_payload(lang),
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
    return render(
        request,
        "pages/about.html",
        {"form": form, "share": share_payload(current_lang(request))},
    )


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
    lang = current_lang(request)
    ctc_ld = dumps_ld(
        tool_ld(
            request,
            "Annual CTC Calculator" if lang == "en" else "ஆண்டு CTC கணக்கீடு",
            "Rough India annual CTC to monthly in-hand salary estimator with fixed, variable, and PF breakdown.",
            category="FinanceApplication",
        )
    )
    context["page_ld"] = ctc_ld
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
    response = redirect(safe_next(request.GET.get("next"), request))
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


def district_index(request):
    lang = current_lang(request)
    counts = dict(
        JobRequest.objects.values_list("district").annotate(c=Count("pk"))
    )
    rows = []
    for info in all_districts(lang):
        info["count"] = counts.get(info["slug"], 0)
        rows.append(info)
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "மாவட்டங்கள்" if lang == "ta" else "Tamil Nadu Districts",
            "url": request.build_absolute_uri(reverse("pages:district-index")),
        },
    ]
    return render(
        request,
        "pages/districts/index.html",
        {
            "districts": rows,
            "crumbs": crumbs,
            "page_ld": dumps_ld(breadcrumb_ld(request, crumbs)),
        },
    )


def district_detail(request, district):
    lang = current_lang(request)
    info = get_district_info(district, lang)
    if not info:
        raise Http404()
    district_posts = list(
        JobRequest.objects.select_related("author")
        .annotate(comment_count=Count("comments"))
        .filter(district=district)
        .order_by("-created_at", "-pk")[:12]
    )
    post_count = JobRequest.objects.filter(district=district).count()
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "மாவட்டங்கள்" if lang == "ta" else "Tamil Nadu Districts",
            "url": request.build_absolute_uri(reverse("pages:district-index")),
        },
        {
            "name": info["name"],
            "url": request.build_absolute_uri(request.path),
        },
    ]
    if lang == "ta":
        faq_pairs = [
            (
                f"{info['name']} மாவட்டத்தில் எங்கு அதிக வேலை வாய்ப்புகள் உள்ளன?",
                f"{info['name']} மாவட்டத்தின் முக்கிய வேலைப் பகுதிகள்: {info['hubs']}. முக்கிய துறைகள்: {info['sectors']}.",
            ),
            (
                f"{info['name']} வேலைக்கு வேலைPechu-இல் கட்டணம் உள்ளதா?",
                "இல்லை. வேலைPechu முற்றிலும் இலவசம்; வேலைக்காக யாரிடமும் பணம் செலுத்த வேண்டாம்.",
            ),
        ]
    else:
        faq_pairs = [
            (
                f"Where are the main hiring hubs in {info['name_en']} district?",
                f"Key towns and work hubs in {info['name_en']} include {info['hubs_en']}. Major sectors include {info['sectors_en']}.",
            ),
            (
                f"Is it free to post a job request for {info['name_en']} on வேலைPechu?",
                "Yes. Posting a job request and receiving public replies is completely free. Never pay anyone for a job or interview.",
            ),
        ]
    collection_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": f"Jobs & Job Requests in {info['name_en']}, Tamil Nadu",
        "url": request.build_absolute_uri(request.path),
        "inLanguage": ["en", "ta"],
        "about": {
            "@type": "AdministrativeArea",
            "name": f"{info['name_en']}, Tamil Nadu, India",
        },
    }
    page_ld = dumps_ld(
        {
            "@context": "https://schema.org",
            "@graph": [
                collection_ld,
                breadcrumb_ld(request, crumbs),
                faq_ld(faq_pairs),
            ],
        }
    )
    return render(
        request,
        "pages/districts/detail.html",
        {
            "district": info,
            "posts": district_posts,
            "post_count": post_count,
            "faq_pairs": faq_pairs,
            "categories": Category.choices,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(lang),
        },
    )


def _layoff_crumbs(request, lang, current_name=None):
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "பணிநீக்க உதவி" if lang == "ta" else "Layoff Support",
            "url": request.build_absolute_uri(reverse("pages:layoff-hub")),
        },
    ]
    if current_name:
        crumbs.append({"name": current_name, "url": request.build_absolute_uri(request.path)})
    return crumbs


def layoff_hub(request):
    lang = current_lang(request)
    guides = [
        {
            "slug": guide["slug"],
            "title": guide["title_ta"] if lang == "ta" else guide["title_en"],
            "desc": guide["desc_ta"] if lang == "ta" else guide["desc_en"],
        }
        for guide in LAYOFF_GUIDES
    ]
    latest_news = [
        {
            "slug": item["slug"],
            "company": item["company"],
            "cat": item["cat_ta"] if lang == "ta" else item["cat_en"],
            "title": item["title_ta"] if lang == "ta" else item["title_en"],
            "summary": item["summary_ta"] if lang == "ta" else item["summary_en"],
            "published": item["published"],
            "published_display": format_news_date(item["published"], lang),
            "read_mins": item["read_mins"],
        }
        for item in LAYOFF_NEWS[:3]
    ]
    recent_stories = list(
        LayoffStory.objects.select_related("author")
        .annotate(comment_count=Count("comments", distinct=True))
        .order_by("-created_at", "-pk")[:3]
    )
    urgent_posts = list(
        JobRequest.objects.select_related("author")
        .annotate(comment_count=Count("comments"))
        .filter(situation__in=(JobRequest.Situation.LAYOFF, JobRequest.Situation.IMMEDIATE))
        .order_by("-created_at", "-pk")[:6]
    )
    crumbs = _layoff_crumbs(request, lang)
    total_items = sum(len(phase["items"]) for phase in CHECKLIST_PHASES)
    return render(
        request,
        "pages/layoff/hub.html",
        {
            "layoff_tab": "hub",
            "phases": CHECKLIST_PHASES,
            "total_items": total_items,
            "guides": guides,
            "latest_news": latest_news,
            "recent_stories": recent_stories,
            "urgent_posts": urgent_posts,
            "crumbs": crumbs,
            "page_ld": dumps_ld(breadcrumb_ld(request, crumbs)),
            "share": share_payload(lang),
        },
    )


def layoff_news_index(request):
    lang = current_lang(request)
    articles = [
        {
            "slug": item["slug"],
            "category": item["category"],
            "cat": item["cat_ta"] if lang == "ta" else item["cat_en"],
            "company": item["company"],
            "dateline": item["dateline_ta"] if lang == "ta" else item["dateline_en"],
            "title": item["title_ta"] if lang == "ta" else item["title_en"],
            "summary": item["summary_ta"] if lang == "ta" else item["summary_en"],
            "published": item["published"],
            "published_display": format_news_date(item["published"], lang),
            "read_mins": item["read_mins"],
            "search": f"{item['company']} {item['dateline_en']} {item['title_en']} {item['title_ta']} {item['summary_en']}".lower(),
        }
        for item in LAYOFF_NEWS
    ]
    crumbs = _layoff_crumbs(
        request,
        lang,
        "பணிநீக்கச் செய்திகள்" if lang == "ta" else "Layoff News & Updates",
    )
    collection_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "India & Tamil Nadu Layoff News & Company Briefings",
        "url": request.build_absolute_uri(request.path),
        "inLanguage": ["en", "ta"],
    }
    page_ld = dumps_ld({"@context": "https://schema.org", "@graph": [collection_ld, breadcrumb_ld(request, crumbs)]})
    return render(
        request,
        "pages/layoff/news_index.html",
        {
            "layoff_tab": "news",
            "articles": articles,
            "news_categories": NEWS_CATEGORIES,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(lang),
        },
    )


def layoff_news_detail(request, slug):
    item = get_layoff_news(slug)
    if not item:
        raise Http404()
    lang = current_lang(request)
    title = item["title_ta"] if lang == "ta" else item["title_en"]
    summary = item["summary_ta"] if lang == "ta" else item["summary_en"]
    takeaway = item["takeaway_ta"] if lang == "ta" else item["takeaway_en"]
    cat = item["cat_ta"] if lang == "ta" else item["cat_en"]
    dateline = item["dateline_ta"] if lang == "ta" else item["dateline_en"]
    published_display = format_news_date(item["published"], lang)
    sections = [
        {
            "heading": sec["h_ta"] if lang == "ta" else sec["h_en"],
            "paragraphs": [
                p.strip()
                for p in (sec["p_ta"] if lang == "ta" else sec["p_en"]).split("\n\n")
                if p.strip()
            ],
        }
        for sec in item["sections"]
    ]
    checklist = item["checklist_ta"] if lang == "ta" else item["checklist_en"]
    sources = [
        {
            "name": src["name_ta"] if lang == "ta" else src["name_en"],
            "note": src["note_ta"] if lang == "ta" else src["note_en"],
            "url": src["url"],
            "official": bool(src.get("official")),
            "rel": "noopener noreferrer" if src.get("official") else "noopener noreferrer nofollow",
        }
        for src in item.get("sources", ())
    ]
    same_cat = [other for other in LAYOFF_NEWS if other["slug"] != slug and other["category"] == item["category"]]
    rights_guides = [
        other
        for other in LAYOFF_NEWS
        if other["slug"] != slug and other["category"] == "rights-policy" and other not in same_cat
    ]
    fallback = [
        other
        for other in LAYOFF_NEWS
        if other["slug"] != slug and other not in same_cat and other not in rights_guides
    ]
    related = [
        {
            "slug": other["slug"],
            "company": other["company"],
            "cat": other["cat_ta"] if lang == "ta" else other["cat_en"],
            "title": other["title_ta"] if lang == "ta" else other["title_en"],
            "published": other["published"],
            "published_display": format_news_date(other["published"], lang),
            "read_mins": other["read_mins"],
        }
        for other in (same_cat + rights_guides + fallback)[:4]
    ]
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "பணிநீக்க உதவி" if lang == "ta" else "Layoff Support",
            "url": request.build_absolute_uri(reverse("pages:layoff-hub")),
        },
        {
            "name": "பணிநீக்கச் செய்திகள்" if lang == "ta" else "Layoff News",
            "url": request.build_absolute_uri(reverse("pages:layoff-news-index")),
        },
        {"name": title, "url": request.build_absolute_uri(request.path)},
    ]
    en_words = " ".join(
        [item["title_en"], item["summary_en"], item["takeaway_en"]]
        + [sec["h_en"] + " " + sec["p_en"] for sec in item["sections"]]
        + list(item.get("checklist_en", ()))
    ).split()
    article_ld = {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": item["title_en"],
        "description": item["summary_en"],
        "articleSection": item["cat_en"],
        "dateline": item["dateline_en"],
        "wordCount": len(en_words),
        "datePublished": item["published"],
        "dateModified": item["published"],
        "mainEntityOfPage": request.build_absolute_uri(request.path),
        "url": request.build_absolute_uri(request.path),
        "inLanguage": ["en", "ta"],
        "citation": [src["url"] for src in item.get("sources", ())],
        "author": {"@type": "Organization", "name": "வேலைPechu Career Desk"},
        "publisher": {
            "@type": "Organization",
            "name": "வேலைPechu",
            "logo": {"@type": "ImageObject", "url": request.build_absolute_uri("/static/logo.png")},
        },
    }
    page_ld = dumps_ld({"@context": "https://schema.org", "@graph": [article_ld, breadcrumb_ld(request, crumbs)]})
    return render(
        request,
        "pages/layoff/news_detail.html",
        {
            "layoff_tab": "news",
            "article": item,
            "article_title": title,
            "article_summary": summary,
            "article_takeaway": takeaway,
            "article_cat": cat,
            "article_dateline": dateline,
            "article_date": published_display,
            "sections": sections,
            "checklist": checklist,
            "sources": sources,
            "related_news": related,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(lang),
        },
    )


def _settlement_error(request, kind):
    ta = current_lang(request) == "ta"
    messages_map = {
        "gross": (
            "சரியான மாத மொத்த சம்பளத்தை (Gross salary) உள்ளிடவும்.",
            "Enter a valid monthly gross salary.",
        ),
        "basic": (
            "மாத அடிப்படை சம்பளம் (Basic) 0-க்கு மேல் மற்றும் மொத்த சம்பளத்திற்குள் இருக்க வேண்டும்.",
            "Monthly basic salary must be positive and not exceed monthly gross.",
        ),
        "years": (
            "பணி ஆண்டுகள் 0 முதல் 50 வரை இருக்க வேண்டும்.",
            "Years of service must be between 0 and 50.",
        ),
        "notice": (
            "நோட்டீஸ் நாட்கள் 0 முதல் 180 வரை இருக்க வேண்டும்.",
            "Notice period days must be between 0 and 180.",
        ),
        "leave": (
            "மீதமுள்ள விடுப்பு நாட்கள் 0 முதல் 300 வரை இருக்க வேண்டும்.",
            "Unused leave days must be between 0 and 300.",
        ),
        "expenses": (
            "சரியான மாத செலவுத் தொகையை உள்ளிடவும்.",
            "Enter a valid monthly expense amount.",
        ),
        "savings": (
            "சரியான சேமிப்புத் தொகையை உள்ளிடவும்.",
            "Enter a valid savings amount.",
        ),
    }
    ta_msg, en_msg = messages_map.get(
        kind,
        ("சரியான எண்களை உள்ளிடவும்.", "Check the numbers and try again."),
    )
    return ta_msg if ta else en_msg


def layoff_settlement(request):
    lang = current_lang(request)
    crumbs = _layoff_crumbs(
        request,
        lang,
        "செட்டில்மென்ட் & சேமிப்பு" if lang == "ta" else "Final Settlement & Savings",
    )
    settlement_ld = dumps_ld(
        {
            "@context": "https://schema.org",
            "@graph": [
                breadcrumb_ld(request, crumbs),
                tool_ld(
                    request,
                    "Final Settlement, Gratuity & Savings Calculator",
                    "Estimate India notice period pay, unused leave cash, gratuity, and monthly savings duration after a layoff.",
                    category="FinanceApplication",
                ),
            ],
        }
    )
    source = request.POST if request.method == "POST" else {}
    context = {
        "layoff_tab": "settlement",
        "crumbs": crumbs,
        "page_ld": settlement_ld,
        "gross_input": source.get("gross", ""),
        "basic_input": source.get("basic", ""),
        "years_input": source.get("years", ""),
        "notice_input": source.get("notice", ""),
        "leave_input": source.get("leave", ""),
        "expenses_input": source.get("expenses", ""),
        "savings_input": source.get("savings", ""),
        "fixed_term": source.get("fixed_term") in {"1", "on", "true"},
        "result": None,
        "error": "",
    }
    if request.method == "POST":
        try:
            gross = parse_decimal_field(source.get("gross"))
            basic = parse_decimal_field(source.get("basic"))
            years = parse_decimal_field(source.get("years"), default=Decimal("0"))
            notice_days = parse_decimal_field(source.get("notice"), default=Decimal("0"))
            leave_days = parse_decimal_field(source.get("leave"), default=Decimal("0"))
            expenses = parse_decimal_field(source.get("expenses"))
            savings = parse_decimal_field(source.get("savings"))
            context["result"] = estimate_settlement(
                monthly_gross=gross,
                monthly_basic=basic,
                years=years,
                notice_days=notice_days,
                leave_days=leave_days,
                monthly_expenses=expenses,
                savings=savings,
                fixed_term=context["fixed_term"],
                lang=lang,
            )
        except (InvalidOperation, ValueError) as exc:
            context["error"] = _settlement_error(request, str(exc))
    return render(request, "pages/layoff/settlement.html", context)


def layoff_scam_check(request):
    lang = current_lang(request)
    crumbs = _layoff_crumbs(
        request,
        lang,
        "போலி வேலை / HR சோதனை" if lang == "ta" else "Fake Job / HR Check",
    )
    message_text = ""
    analysis = None
    if request.method == "POST":
        if not allow_rate(request, "scam"):
            message_text = (request.POST.get("message") or "").strip()[:4000]
            analysis = {
                "level": "medium",
                "score": 0,
                "flags": [],
                "flag_count": 0,
                "rate_limited": True,
            }
        else:
            message_text = (request.POST.get("message") or "").strip()[:4000]
            if message_text:
                analysis = analyze_message(message_text)
    scam_ld = dumps_ld(
        {
            "@context": "https://schema.org",
            "@graph": [
                breadcrumb_ld(request, crumbs),
                tool_ld(
                    request,
                    "Fake Job / HR Message Check",
                    "Free private checker to spot fake job fees, WhatsApp HR scams, and Aadhaar/OTP traps in Tamil Nadu.",
                    category="UtilitiesApplication",
                ),
            ],
        }
    )
    return render(
        request,
        "pages/layoff/scam_check.html",
        {
            "layoff_tab": "scam",
            "crumbs": crumbs,
            "page_ld": scam_ld,
            "message_text": message_text,
            "analysis": analysis,
            "samples": SAMPLE_SCAMS,
        },
    )


def layoff_decoder(request):
    lang = current_lang(request)
    crumbs = _layoff_crumbs(
        request,
        lang,
        "HR வார்த்தைகள் & மாதிரி மின்னஞ்சல்" if lang == "ta" else "HR Words & Sample Emails",
    )
    faq_pairs = [
        (
            item["phrase_ta"] if lang == "ta" else item["phrase_en"],
            (item["meaning_ta"] + " " + item["ask_ta"]) if lang == "ta" else (item["meaning_en"] + " " + item["ask_en"]),
        )
        for item in HR_DECODER_ITEMS[:5]
    ]
    decoder_ld = dumps_ld(
        {
            "@context": "https://schema.org",
            "@graph": [
                breadcrumb_ld(request, crumbs),
                faq_ld(faq_pairs),
            ],
        }
    )
    return render(
        request,
        "pages/layoff/decoder.html",
        {
            "layoff_tab": "decoder",
            "crumbs": crumbs,
            "page_ld": decoder_ld,
            "decoder_items": HR_DECODER_ITEMS,
            "scripts": COPY_SCRIPTS,
            "share": share_payload(lang),
        },
    )


def layoff_guide_detail(request, slug):
    guide = get_layoff_guide(slug)
    if not guide:
        raise Http404()
    lang = current_lang(request)
    title = guide["title_ta"] if lang == "ta" else guide["title_en"]
    desc = guide["desc_ta"] if lang == "ta" else guide["desc_en"]
    sections = [
        {
            "heading": row["h_ta"] if lang == "ta" else row["h_en"],
            "body": row["p_ta"] if lang == "ta" else row["p_en"],
        }
        for row in guide["sections"]
    ]
    other_guides = [
        {
            "slug": row["slug"],
            "title": row["title_ta"] if lang == "ta" else row["title_en"],
        }
        for row in LAYOFF_GUIDES
        if row["slug"] != slug
    ]
    crumbs = _layoff_crumbs(request, lang, title)
    return render(
        request,
        "pages/layoff/guide_detail.html",
        {
            "layoff_tab": "guides",
            "guide": guide,
            "guide_title": title,
            "guide_desc": desc,
            "sections": sections,
            "other_guides": other_guides,
            "crumbs": crumbs,
            "page_ld": dumps_ld(breadcrumb_ld(request, crumbs)),
            "share": share_payload(lang),
        },
    )


def guide_index(request):
    lang = current_lang(request)
    cards = [
        {
            "slug": guide["slug"],
            "title": guide_title(guide, lang),
            "desc": guide_desc(guide, lang),
        }
        for guide in GUIDES
    ]
    return render(
        request,
        "pages/guides/index.html",
        {"guides": cards, "share": share_payload(lang)},
    )


def guide_detail(request, slug):
    guide = get_guide(slug)
    if not guide:
        raise Http404()
    lang = current_lang(request)
    sections = [
        {
            "heading": row["h_ta"] if lang == "ta" else row["h_en"],
            "body": row["p_ta"] if lang == "ta" else row["p_en"],
        }
        for row in guide["sections"]
    ]
    return render(
        request,
        "pages/guides/detail.html",
        {
            "guide": guide,
            "guide_title": guide_title(guide, lang),
            "guide_desc": guide_desc(guide, lang),
            "sections": sections,
            "district": guide.get("district") or "",
            "share": share_payload(lang),
        },
    )


def google_site_verify(request, token):
    filename = (settings.GOOGLE_SITE_VERIFICATION_FILE or "").strip()
    if not filename:
        raise Http404()
    expected = filename
    if expected.startswith("google") and expected.endswith(".html"):
        expected = expected[len("google") : -len(".html")]
    if token != expected:
        raise Http404()
    body = f"google-site-verification: google{token}.html\n"
    return HttpResponse(body, content_type="text/html; charset=utf-8")


def feed_page(request):
    posts = list(
        JobRequest.objects.select_related("author")
        .annotate(comment_count=Count("comments"))
        .order_by("-created_at", "-pk")[:40]
    )
    return render(request, "pages/feed.html", {"posts": posts})


def health(request):
    from django.db import connection

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return HttpResponse("db", status=503, content_type="text/plain")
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
            "Disallow: /layoff/stories/new/",
            "Disallow: /layoff/stories/comments/",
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

    body = _sitemap_body(sitemap_pairs(request))
    response = HttpResponse(body, content_type="application/xml; charset=utf-8")
    response["Cache-Control"] = "public, max-age=300"
    return response


def _sitemap_body(entries):
    # Build XML here so HTML context processors cannot 500 the sitemap.
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    quote = {'"': "&quot;"}
    for entry in entries:
        loc = escape(entry["loc"])
        parts.append("<url>")
        parts.append(f"<loc>{loc}</loc>")
        if entry.get("lastmod"):
            parts.append(f"<lastmod>{escape(entry['lastmod'])}</lastmod>")
        for alt in entry.get("alternates") or []:
            href = escape(alt["href"], quote)
            lang = escape(alt["lang"])
            parts.append(
                f'<xhtml:link rel="alternate" hreflang="{lang}" href="{href}"/>'
            )
        parts.append("</url>")
    parts.append("</urlset>")
    return "\n".join(parts) + "\n"
