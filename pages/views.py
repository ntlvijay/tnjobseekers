import logging
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from functools import lru_cache

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.db import DatabaseError
from django.db.models import Count
from django.http import Http404, HttpResponse, HttpResponseNotFound
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from xml.sax.saxutils import escape

from listings.choices import Category, District
from moderation.ratelimit import allow_rate
from pages.cache_utils import (
    DB_CIRCUIT_BREAKER_KEY,
    DB_CIRCUIT_BREAKER_TTL,
    PAGE_MICROCACHE_TTL,
    apply_conditional_etag,
    cached_db_read as _cached_db_read,
    clear_db_circuit as _clear_db_circuit,
    db_circuit_open as _db_circuit_open,
    jr_cache_ver as _jr_cache_ver,
    story_cache_ver as _story_cache_ver,
    trip_db_circuit as _trip_db_circuit,
)
from pages.districts_data import (
    FEATURED_DISTRICT_SLUGS,
    all_districts,
    district_label,
    get_district_info,
)
from pages.forms import FeedbackForm
from pages.guides import (
    CTC_FAQS,
    GUIDES,
    LEGACY_DISTRICT_GUIDE_SLUGS,
    RESUME_FAQS,
    get_guide,
    guide_desc,
    guide_title,
)
from pages.layoff_data import (
    CHECKLIST_PHASES,
    COPY_SCRIPTS,
    HR_DECODER_ITEMS,
    LAYOFF_GUIDES,
    SCAM_CHECK_FAQS,
    SETTLEMENT_FAQS,
    get_layoff_guide,
)
from pages.layoff_news_data import (
    LAYOFF_NEWS,
    NEWS_CATEGORIES,
    format_news_date,
    get_layoff_news,
    news_meta_desc,
    news_seo_title,
)
from pages.layoff_tracker_data import TRACKER_FILTERS, TRACKER_ROWS, news_for_district
from pages.notice_buyout import estimate_notice_buyout
from pages.pf_calculator import estimate_pf_withdrawal
from pages.scam_check import SAMPLE_SCAMS, analyze_message
from pages.seo import (
    SITE_LASTMOD,
    article_ld,
    breadcrumb_ld,
    collection_ld,
    dumps_ld,
    faq_ld,
    graph_ld,
    item_list_ld,
    localize_path,
    tool_ld,
)
from pages.settlement import estimate_settlement, parse_decimal_field
from pages.share import share_payload
from seekers.models import JobRequest, LayoffStory
from seekers.views import POSTED_CHOICES
from pages.ctc import estimate_annual_ctc, format_inr, parse_money
from pages.language import LANG_COOKIE, current_lang, safe_next


logger = logging.getLogger(__name__)

_JOB_REQUEST_CARD_FIELDS = (
    "id",
    "author_id",
    "title",
    "slug",
    "district",
    "category",
    "situation",
    "is_hired",
    "description",
    "created_at",
    "author__id",
    "author__first_name",
)

_LAYOFF_STORY_CARD_FIELDS = (
    "id",
    "author_id",
    "title",
    "slug",
    "sector",
    "district",
    "stage",
    "body",
    "is_anonymous",
    "created_at",
    "author__id",
    "author__first_name",
)


def _job_request_card_qs():
    return (
        JobRequest.objects.select_related("author")
        .only(*_JOB_REQUEST_CARD_FIELDS)
        .annotate(comment_count=Count("comments"))
    )


def _layoff_story_card_qs():
    return (
        LayoffStory.objects.select_related("author")
        .only(*_LAYOFF_STORY_CARD_FIELDS)
        .annotate(comment_count=Count("comments", distinct=True))
    )


def _cached_page_ld(request, key_suffix, builder):
    lang = current_lang(request)
    cache_key = f"vp:ld:{key_suffix}:{request.scheme}:{request.get_host()}:{lang}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    value = builder()
    cache.set(cache_key, value, 3600)
    return value


def _render_cacheable(request, template_name, context=None):
    return apply_conditional_etag(
        request,
        render(request, template_name, context),
        cache_control="private, no-cache",
    )


@lru_cache(maxsize=4)
def _featured_districts(lang):
    return tuple(
        {"slug": slug, "label": district_label(slug, lang)}
        for slug in FEATURED_DISTRICT_SLUGS
    )


@lru_cache(maxsize=4)
def _all_news_cards(lang):
    return tuple(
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
    )


@lru_cache(maxsize=4)
def _latest_news_cards(lang):
    return _all_news_cards(lang)[:3]


@lru_cache(maxsize=4)
def _layoff_guides_cards(lang):
    return tuple(
        {
            "slug": guide["slug"],
            "title": guide["title_ta"] if lang == "ta" else guide["title_en"],
            "desc": guide["desc_ta"] if lang == "ta" else guide["desc_en"],
        }
        for guide in LAYOFF_GUIDES
    )


_GUIDE_UI_META = {
    "basic-salary-50-percent-rule-india": ("Salary & Labour Law", "ஊதியம் & சட்டம்", "calculator", 5, True),
    "payslip-terms-meaning-tamil": ("Payslip & Tax", "சம்பளச் சீட்டு", "file-text", 5, True),
    "tamil-nadu-employment-office-registration": ("Govt Portals", "அரசு தளம்", "map-pin", 4, True),
    "job-scams": ("Job Safety", "மோசடி தடுப்பு", "shield-alert", 4, False),
    "how-to-post": ("Job Search", "வேலைத் தேடல்", "pen-line", 3, False),
    "how-this-site-works": ("Getting Started", "தொடக்கம்", "sparkles", 3, False),
    "community-rules": ("Community Safety", "சமூக விதிகள்", "check-circle", 3, False),
}

DISTRICT_REGION_FILTERS = (
    ("all", "All Districts", "அனைத்தும்"),
    ("metro", "Chennai Metro", "சென்னை பகுதி"),
    ("west", "West / Kongu", "மேற்கு / கொங்கு"),
    ("south", "South TN", "தென் தமிழ்நாடு"),
    ("central", "Central & Delta", "மத்திய & டெல்டா"),
    ("north", "North & Vellore", "வடக்கு & வேலூர்"),
)

_DISTRICT_REGIONS = {
    "chennai": "metro",
    "chengalpattu": "metro",
    "kanchipuram": "metro",
    "tiruvallur": "metro",
    "coimbatore": "west",
    "tiruppur": "west",
    "erode": "west",
    "salem": "west",
    "namakkal": "west",
    "karur": "west",
    "nilgiris": "west",
    "dharmapuri": "west",
    "krishnagiri": "west",
    "madurai": "south",
    "dindigul": "south",
    "theni": "south",
    "virudhunagar": "south",
    "sivaganga": "south",
    "ramanathapuram": "south",
    "thoothukudi": "south",
    "tirunelveli": "south",
    "tenkasi": "south",
    "kanniyakumari": "south",
    "tiruchirappalli": "central",
    "thanjavur": "central",
    "tiruvarur": "central",
    "nagapattinam": "central",
    "mayiladuthurai": "central",
    "pudukkottai": "central",
    "ariyalur": "central",
    "perambalur": "central",
    "cuddalore": "central",
    "vellore": "north",
    "ranipet": "north",
    "tirupathur": "north",
    "tiruvannamalai": "north",
    "viluppuram": "north",
    "kallakurichi": "north",
}


@lru_cache(maxsize=4)
def _career_guides_cards(lang):
    cards = []
    for guide in GUIDES:
        cat_en, cat_ta, icon_name, read_mins, featured = _GUIDE_UI_META.get(
            guide["slug"], ("Career Guide", "வழிகாட்டி", "book-open", 3, False)
        )
        cards.append(
            {
                "slug": guide["slug"],
                "title": guide_title(guide, lang),
                "desc": guide_desc(guide, lang),
                "cat": cat_ta if lang == "ta" else cat_en,
                "icon": icon_name,
                "read_mins": read_mins,
                "featured": featured,
            }
        )
    cards.sort(key=lambda c: not c["featured"])
    return tuple(cards)


@lru_cache(maxsize=4)
def _tracker_rows_for_lang(lang):
    return tuple(
        {
            "company": r["company"],
            "group": r["group"],
            "status": r["status"],
            "status_label": r["status_ta"] if lang == "ta" else r["status_en"],
            "tn_hubs": r["tn_hubs_ta"] if lang == "ta" else r["tn_hubs_en"],
            "impact": r["impact_ta"] if lang == "ta" else r["impact_en"],
            "news_slug": r["news_slug"],
            "district_slug": r["district_slug"],
            "search": f"{r['company']} {r['tn_hubs_en']} {r['tn_hubs_ta']} {r['impact_en']} {r['status_en']}".lower(),
        }
        for r in TRACKER_ROWS
    )


@lru_cache(maxsize=64)
def _news_word_count(slug):
    item = get_layoff_news(slug)
    if not item:
        return 0
    return len(
        " ".join(
            [item["title_en"], item["summary_en"], item["takeaway_en"]]
            + [sec["h_en"] + " " + sec["p_en"] for sec in item["sections"]]
            + list(item.get("checklist_en", ()))
        ).split()
    )


def _latest_stories():
    cache_key = f"vp:latest_stories:{_story_cache_ver()}"
    return _cached_db_read(
        cache_key,
        lambda: list(_layoff_story_card_qs().order_by("-created_at", "-pk")[:3]),
        list,
        label="latest_stories",
    )


def home(request):
    lang = current_lang(request)
    posts = _cached_db_read(
        f"vp:home:posts:{_jr_cache_ver()}",
        lambda: list(_job_request_card_qs().order_by("-created_at", "-pk")[:10]),
        list,
        label="home job requests",
    )
    featured_districts = _featured_districts(lang)
    latest_news = _latest_news_cards(lang)
    latest_stories = _latest_stories()
    return _render_cacheable(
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
            "share": share_payload(lang, request=request),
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
                try:
                    note.save()
                except DatabaseError:
                    _trip_db_circuit()
                    logger.warning("about: database unavailable while saving feedback")
                    form.add_error(
                        None,
                        "தற்காலிகத் தொழில்நுட்பக் கோளாறு. சிறிது நேரம் கழித்து மீண்டும் முயல்க."
                        if current_lang(request) == "ta"
                        else "Temporarily unable to save your message. Please try again in a moment.",
                    )
                else:
                    messages.success(request, _feedback_thanks(request))
                    return redirect(_about_url(request))
    lang = current_lang(request)
    about_ld = _cached_page_ld(
        request,
        "about_page",
        lambda: dumps_ld(
            graph_ld(
                {
                    "@type": "AboutPage",
                    "name": "வேலைPechu பற்றி" if lang == "ta" else "About வேலைPechu",
                    "url": request.build_absolute_uri(request.path),
                    "inLanguage": "ta-IN" if lang == "ta" else "en-IN",
                },
                {
                    "@type": "ContactPage",
                    "name": "தொடர்பு — வேலைPechu" if lang == "ta" else "Contact வேலைPechu",
                    "url": request.build_absolute_uri(request.path) + "#write-to-us",
                    "inLanguage": "ta-IN" if lang == "ta" else "en-IN",
                },
            )
        ),
    )
    return render(
        request,
        "pages/about.html",
        {
            "form": form,
            "page_ld": about_ld,
            "share": share_payload(
                lang,
                request=request,
                title="வேலைPechu பற்றி" if lang == "ta" else "About வேலைPechu",
            ),
        },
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
    return _render_cacheable(request, "pages/disclaimer.html")


def privacy(request):
    return _render_cacheable(request, "pages/privacy.html")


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
            annual_val = breakdown["annual"]
            annual_pf = breakdown["employee_pf"] * 12
            annual_in = breakdown["annual_in_hand"]
            var_val = breakdown["variable"]
            if annual_val > 0:
                pct_takehome = min(
                    100,
                    int((annual_in * 100 / annual_val).quantize(Decimal("1"), rounding=ROUND_HALF_UP)),
                )
                if var_val > 0:
                    pct_pf = min(
                        100 - pct_takehome,
                        int((annual_pf * 100 / annual_val).quantize(Decimal("1"), rounding=ROUND_HALF_UP)),
                    )
                    pct_var = max(0, 100 - pct_takehome - pct_pf)
                else:
                    pct_pf = max(0, 100 - pct_takehome) if annual_pf > 0 else 0
                    pct_var = 0
            else:
                pct_takehome = pct_pf = pct_var = 0
            context["result"] = {
                "annual": format_inr(annual_val),
                "fixed": format_inr(breakdown["fixed"]),
                "variable": format_inr(var_val),
                "monthly_fixed": format_inr(breakdown["monthly_fixed"]),
                "pf_percent": breakdown["pf_percent"],
                "basic_guess": format_inr(breakdown["basic_guess"]),
                "employee_pf": format_inr(breakdown["employee_pf"]),
                "annual_employee_pf": format_inr(annual_pf),
                "monthly_in_hand": format_inr(breakdown["monthly_in_hand"]),
                "annual_in_hand": format_inr(annual_in),
                "annual_in_hand_with_variable": format_inr(
                    breakdown["annual_in_hand_with_variable"]
                ),
                "has_variable": var_val > 0,
                "looks_monthly": breakdown["looks_monthly"],
                "pct_takehome": pct_takehome,
                "pct_pf": pct_pf,
                "pct_var": pct_var,
            }
    lang = current_lang(request)
    ctc_crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "ஆண்டு CTC கணக்கீடு" if lang == "ta" else "Annual CTC Calculator",
            "url": request.build_absolute_uri(reverse("pages:ctc")),
        },
    ]
    faq_pairs = CTC_FAQS[lang]
    ctc_ld = _cached_page_ld(
        request,
        "ctc",
        lambda: dumps_ld(
            graph_ld(
                breadcrumb_ld(request, ctc_crumbs),
                tool_ld(
                    request,
                    "ஆண்டு CTC கணக்கீடு" if lang == "ta" else "Annual CTC Calculator",
                    (
                        "நிலையான ஊதியம், மாறும் ஊதியம் மற்றும் PF பிடித்தத்துடன் மாதக் கை ஊதியத்தைக் கணக்கிடும் இலவசக் கருவி."
                        if lang == "ta"
                        else "Rough India annual CTC to monthly in-hand salary estimator with fixed, variable, and PF breakdown."
                    ),
                    category="FinanceApplication",
                ),
                faq_ld(faq_pairs),
            )
        ),
    )
    context["crumbs"] = ctc_crumbs
    context["faq_pairs"] = faq_pairs
    context["page_ld"] = ctc_ld
    context["page_og_image"] = request.build_absolute_uri("/static/og/ctc-calculator.jpg")
    context["share"] = share_payload(
        lang,
        request=request,
        title="ஆண்டு CTC & மாத சம்பள கணக்கீடு" if lang == "ta" else "Annual CTC to In-Hand Salary Calculator",
    )
    return _render_cacheable(request, "pages/ctc.html", context)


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
    response["Cache-Control"] = "no-store"
    response.set_cookie(
        LANG_COOKIE,
        code,
        max_age=60 * 60 * 24 * 365,
        samesite="Lax",
        secure=request.is_secure(),
        path="/",
    )
    return response


def resume(request):
    lang = current_lang(request)
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "ரெஸ்யூம் வழிகாட்டி" if lang == "ta" else "Resume Checklist",
            "url": request.build_absolute_uri(reverse("pages:resume")),
        },
    ]
    faq_pairs = RESUME_FAQS[lang]
    resume_ld = _cached_page_ld(
        request,
        "resume",
        lambda: dumps_ld(
            graph_ld(
                article_ld(
                    request,
                    "ரெஸ்யூம் (Resume) சரிபார்ப்பு வழிகாட்டி" if lang == "ta" else "Resume Checklist for Tamil Nadu Job Seekers",
                    (
                        "தமிழ்நாட்டு வேலைவாய்ப்புகளுக்கு ரெஸ்யூம் தயாரிக்கும் முன் சரிபார்க்க வேண்டிய 8 நடைமுறைக் குறிப்புகள்."
                        if lang == "ta"
                        else "A practical 8-point checklist to review before sending your resume for jobs in Tamil Nadu."
                    ),
                    SITE_LASTMOD,
                ),
                breadcrumb_ld(request, crumbs),
                faq_ld(faq_pairs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/resume.html",
        {
            "page_ld": resume_ld,
            "crumbs": crumbs,
            "faq_pairs": faq_pairs,
            "share": share_payload(
                lang,
                request=request,
                title="ரெஸ்யூம் சரிபார்ப்பு வழிகாட்டி" if lang == "ta" else "Resume Checklist for Tamil Nadu Job Seekers",
            ),
        },
    )


def district_index(request):
    lang = current_lang(request)
    counts = _cached_db_read(
        "vp:district_counts",
        lambda: dict(JobRequest.objects.values_list("district").annotate(c=Count("pk"))),
        dict,
        label="district_index counts",
    )
    rows = []
    for info in all_districts(lang):
        info["count"] = counts.get(info["slug"], 0)
        info["region"] = _DISTRICT_REGIONS.get(info["slug"], "central")
        info["search"] = f"{info['slug']} {info['name_en']} {info['name']} {info['hubs_en']} {info['hubs']} {info['sectors_en']} {info['sectors']}".lower()
        rows.append(info)
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "மாவட்டங்கள்" if lang == "ta" else "Tamil Nadu Districts",
            "url": request.build_absolute_uri(reverse("pages:district-index")),
        },
    ]
    page_ld = _cached_page_ld(
        request,
        "districts",
        lambda: dumps_ld(
            graph_ld(
                collection_ld(
                    request,
                    "தமிழ்நாடு மாவட்ட வாரியான வேலைத் தேவைகள்" if lang == "ta" else "Tamil Nadu District Job Guides & Requests",
                    description=(
                        "தமிழ்நாட்டின் அனைத்து மாவட்டங்களுக்கான வேலை மையங்கள், முக்கியத் துறைகள் மற்றும் பொது வேலைத் தேவைகள்."
                        if lang == "ta"
                        else "District-by-district hiring hubs, key sectors, and public job requests across Tamil Nadu."
                    ),
                ),
                breadcrumb_ld(request, crumbs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/districts/index.html",
        {
            "districts": rows,
            "region_filters": DISTRICT_REGION_FILTERS,
            "crumbs": crumbs,
            "page_ld": page_ld,
        },
    )


def district_detail(request, district):
    lang = current_lang(request)
    info = get_district_info(district, lang)
    if not info:
        raise Http404()

    def _load_district_posts():
        rows = list(
            _job_request_card_qs()
            .filter(district=district)
            .order_by("-created_at", "-pk")[:12]
        )
        total = (
            JobRequest.objects.filter(district=district).count()
            if len(rows) == 12
            else len(rows)
        )
        return (rows, total)

    district_posts, post_count = _cached_db_read(
        f"vp:district:{district}:posts:{_jr_cache_ver()}",
        _load_district_posts,
        lambda: ([], 0),
        label=f"district_detail {district} posts",
    )
    district_news = news_for_district(district, lang)
    district_stories = _cached_db_read(
        f"vp:district:{district}:stories:{_story_cache_ver()}",
        lambda: list(
            _layoff_story_card_qs()
            .filter(district=district)
            .order_by("-created_at", "-pk")[:3]
        ),
        list,
        label=f"district_detail {district} stories",
    )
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
                f"{info['name']} மாவட்ட வேலைவாய்ப்பு அலுவலகத்தில் (Employment Office) பதிவு செய்வது எப்படி?",
                f"{info['name']} மாவட்ட வேலைவாய்ப்பு அலுவலகப் பதிவு மற்றும் 3 ஆண்டு புதுப்பித்தல் தமிழ்நாடு அரசின் அதிகாரப்பூர்வ tnvelaivaaippu.gov.in மற்றும் தனியார் வேலைவாய்ப்பு தளமான tnprivatejobs.tn.gov.in ஆகியவற்றில் முற்றிலும் இலவசம். வேலைPechu அரசு அலுவலகம் அல்ல; இது சுயாதீன சமூகத் தளம் மட்டுமே.",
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
                f"How do I register at the {info['name_en']} District Employment Office?",
                f"Official Tamil Nadu District Employment Office registration and 3-year renewal for {info['name_en']} are completely free on the Government of Tamil Nadu portal (tnvelaivaaippu.gov.in) and the official TN Private Job Portal (tnprivatejobs.tn.gov.in). வேலைPechu is an independent community platform, not a government office.",
            ),
            (
                f"Is it free to post a job request for {info['name_en']} on வேலைPechu?",
                "Yes. Posting a job request and receiving public replies is completely free. Never pay anyone for a job or interview.",
            ),
        ]
    dist_collection = collection_ld(
        request,
        (
            f"{info['name']} மாவட்ட வேலைத் தேவைகள் & வழிகாட்டி"
            if lang == "ta"
            else f"Jobs & Job Requests in {info['name_en']}, Tamil Nadu"
        ),
        description=info.get("meta_desc"),
        about={
            "@type": "AdministrativeArea",
            "name": f"{info['name_en']}, Tamil Nadu, India",
        },
    )
    page_ld = _cached_page_ld(
        request,
        f"district:{district}",
        lambda: dumps_ld(
            graph_ld(
                dist_collection,
                breadcrumb_ld(request, crumbs),
                faq_ld(faq_pairs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/districts/detail.html",
        {
            "district": info,
            "posts": district_posts,
            "post_count": post_count,
            "district_news": district_news,
            "district_stories": district_stories,
            "faq_pairs": faq_pairs,
            "categories": Category.choices,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(
                lang,
                request=request,
                title=(
                    f"{info['name']} மாவட்ட வேலை வாய்ப்பு & வழிகாட்டி"
                    if lang == "ta"
                    else f"Jobs & Career Guide for {info['name_en']}, Tamil Nadu"
                ),
            ),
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
    guides = _layoff_guides_cards(lang)
    latest_news = _latest_news_cards(lang)
    recent_stories = _latest_stories()
    urgent_posts = _cached_db_read(
        f"vp:layoff:urgent_posts:{_jr_cache_ver()}",
        lambda: list(
            _job_request_card_qs()
            .filter(situation__in=(JobRequest.Situation.LAYOFF, JobRequest.Situation.IMMEDIATE))
            .order_by("-created_at", "-pk")[:6]
        ),
        list,
        label="layoff_hub urgent job requests",
    )
    crumbs = _layoff_crumbs(request, lang)
    total_items = sum(len(phase["items"]) for phase in CHECKLIST_PHASES)
    return _render_cacheable(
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
            "page_ld": _cached_page_ld(
                request,
                "layoff_hub",
                lambda: dumps_ld(
                    graph_ld(
                        collection_ld(
                            request,
                            "தமிழ்நாடு & இந்தியா பணிநீக்க உதவி & இலவச கருவிகள்"
                            if lang == "ta"
                            else "India & Tamil Nadu Layoff Support, Rights & Free Calculators",
                        ),
                        breadcrumb_ld(request, crumbs),
                        faq_ld(SETTLEMENT_FAQS["ta" if lang == "ta" else "en"][:4]),
                    )
                ),
            ),
            "share": share_payload(
                lang,
                request=request,
                title="தமிழ்நாடு பணிநீக்க உதவி & 48 மணி பட்டியல்" if lang == "ta" else "Tamil Nadu Layoff Support & 48-Hr Checklist",
            ),
        },
    )


def layoff_news_index(request):
    lang = current_lang(request)
    articles = _all_news_cards(lang)
    crumbs = _layoff_crumbs(
        request,
        lang,
        "பணிநீக்கச் செய்திகள்" if lang == "ta" else "Layoff News & Updates",
    )
    page_ld = _cached_page_ld(
        request,
        "news_index",
        lambda: dumps_ld(
            graph_ld(
                collection_ld(
                    request,
                    (
                        "இந்தியா & தமிழ்நாடு பணிநீக்கச் செய்திகள் & நிறுவன விவரங்கள்"
                        if lang == "ta"
                        else "India & Tamil Nadu Layoff News & Company Briefings"
                    ),
                ),
                item_list_ld(
                    request,
                    "பணிநீக்கச் செய்திகள்" if lang == "ta" else "Layoff News Briefings",
                    [
                        {
                            "name": item["title"],
                            "url": request.build_absolute_uri(
                                reverse("pages:layoff-news-detail", kwargs={"slug": item["slug"]})
                            ),
                        }
                        for item in articles
                    ],
                ),
                breadcrumb_ld(request, crumbs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/layoff/news_index.html",
        {
            "layoff_tab": "news",
            "articles": articles,
            "news_categories": NEWS_CATEGORIES,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(
                lang,
                request=request,
                title="பணிநீக்கச் செய்திகள் & நிறுவன மாற்றங்கள்" if lang == "ta" else "India & Tamil Nadu Layoff News & Company Briefings",
            ),
        },
    )


def _news_recommended_tools(item, lang):
    """Build clickable 1-tap tool links matched to each news briefing's content and category."""
    corpus = " ".join(
        [item["slug"], item["title_en"], item["summary_en"]]
        + list(item.get("checklist_en", ()))
    ).lower()
    catalog = {
        "settlement": (
            "pages:layoff-settlement",
            "calculator",
            "இறுதி செட்டில்மென்ட் கணக்கீடு" if lang == "ta" else "Settlement & Gratuity Calculator",
        ),
        "pf": (
            "pages:layoff-pf-calc",
            "calculator",
            "PF & TDS கணக்கீடு" if lang == "ta" else "PF Withdrawal & TDS Calculator",
        ),
        "buyout": (
            "pages:layoff-notice-buyout",
            "file-text",
            "நோட்டீஸ் பைஅவுட் கணக்கீடு" if lang == "ta" else "Notice Buyout Calculator",
        ),
        "scam": (
            "pages:layoff-scam-check",
            "shield-alert",
            "போலி HR / வேலை சோதனை" if lang == "ta" else "Fake Job / HR Check",
        ),
        "decoder": (
            "pages:layoff-decoder",
            "messages-square",
            "HR வார்த்தைகள் & மாதிரி மெயில்" if lang == "ta" else "HR Words & Sample Emails",
        ),
        "tracker": (
            "pages:layoff-tracker",
            "newspaper",
            "பணிநீக்க & ஆளெடுப்பு டிராக்கர்" if lang == "ta" else "Layoff & Hiring Tracker",
        ),
    }
    picks = []
    if any(k in corpus for k in ("pf", "epfo", "form 31", "form 19", "192a", "uan")):
        picks.append("pf")
    if any(k in corpus for k in ("settlement", "gratuity", "severance", "2-day", "retrenchment", "layoff")):
        picks.append("settlement")
    if any(k in corpus for k in ("buyout", "notice", "gcc", "hiring")):
        picks.append("buyout")
    if any(k in corpus for k in ("pip", "bench", "forced", "resign", "hr email", "appraisal")):
        picks.append("decoder")
    if any(k in corpus for k in ("scam", "fake job", "fee", "startup", "fresher")):
        picks.append("scam")
    if not picks:
        picks.extend(["settlement", "pf", "tracker"])
    for fallback_key in ("settlement", "pf", "decoder", "tracker"):
        if len(picks) >= 3:
            break
        if fallback_key not in picks:
            picks.append(fallback_key)

    tools = []
    for key in picks[:3]:
        url_name, icon_name, label = catalog[key]
        tools.append(
            {
                "url": localize_path(reverse(url_name), lang),
                "icon": icon_name,
                "label": label,
            }
        )
    return tools


def _news_district_link(item, lang):
    """Match a briefing to its most relevant Tamil Nadu district hub."""
    slug = item["slug"]
    corpus = f"{slug} {item.get('dateline_en', '')} {item['title_en']}".lower()
    if "tiruppur" in corpus:
        dist = "tiruppur"
    elif "hosur" in corpus:
        dist = "krishnagiri"
    elif "coimbatore" in corpus:
        dist = "coimbatore"
    elif "salem" in corpus:
        dist = "salem"
    elif "madurai" in corpus:
        dist = "madurai"
    else:
        dist = "chennai"
    label = district_label(dist, lang)
    return {
        "slug": dist,
        "label": f"{label} மாவட்டப் பக்கம்" if lang == "ta" else f"{label} District Guide",
        "url": localize_path(reverse("pages:district-detail", kwargs={"district": dist}), lang),
    }


def _news_story_sector(item):
    cat = item.get("category", "")
    if cat == "it-services":
        return "it"
    if cat == "tech-startups":
        return "startup"
    if "auto" in item["slug"] or "textile" in item["slug"]:
        return "manufacturing"
    return ""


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
    page_og_image = request.build_absolute_uri(f"/static/og/news/{item['slug']}.jpg")
    page_ld = _cached_page_ld(
        request,
        f"news:{slug}",
        lambda: dumps_ld(
            graph_ld(
                article_ld(
                    request,
                    title,
                    summary,
                    item["published"],
                    date_modified=item.get("lastmod") or item["published"],
                    image_url=page_og_image,
                    section=cat,
                    is_news=True,
                    citations=[src["url"] for src in item.get("sources", ())],
                    word_count=_news_word_count(slug),
                    dateline=dateline,
                ),
                breadcrumb_ld(request, crumbs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/layoff/news_detail.html",
        {
            "layoff_tab": "news",
            "article": item,
            "article_title": title,
            "article_seo_title": news_seo_title(item, lang),
            "article_published_iso": f"{item['published']}T09:00:00+05:30",
            "article_modified_iso": f"{item.get('lastmod') or item['published']}T09:00:00+05:30",
            "article_summary": summary,
            "article_meta_desc": news_meta_desc(item, lang),
            "article_takeaway": takeaway,
            "article_cat": cat,
            "article_dateline": dateline,
            "article_date": published_display,
            "page_og_image": page_og_image,
            "sections": sections,
            "checklist": checklist,
            "sources": sources,
            "related_news": related,
            "recommended_tools": _news_recommended_tools(item, lang),
            "article_district": _news_district_link(item, lang),
            "story_sector": _news_story_sector(item),
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(lang, request=request, title=title),
        },
    )


def layoff_pf_calculator(request):
    lang = current_lang(request)
    crumbs = _layoff_crumbs(
        request,
        lang,
        "PF எடுப்பு & வரி கணக்கீடு" if lang == "ta" else "PF Withdrawal & TDS Calculator",
    )
    if lang == "ta":
        faq_pairs = [
            (
                "2026 EPF விதிப்படி பணிநீக்கத்திற்குப் பின் எப்போது PF பணத்தை எடுக்கலாம்?",
                "EPF Scheme, 2026 விதிப்படி 1 மாதம் வேலையின்றி இருந்தால் Form 31 மூலம் 75% வரை முன்பணம் எடுக்கலாம் (25% குறைந்தபட்ச இருப்பு கணக்கில் இருக்கும்). 12 மாதங்கள் வேலையின்றி இருந்தால் Form 19 மூலம் 100% முழு PF எடுக்கலாம். (12 மாதத்தை மீண்டும் 2 மாதமாகவும் குறைந்தபட்ச இருப்பை 10%-ஆகவும் குறைக்க EPFO வாரியம் ஒப்புதல் அளித்துள்ளது — அரசிதழ் அறிவிப்பு வெளியானதும் போர்டலில் அமலாகும்.)",
            ),
            (
                "5 ஆண்டு தொடர் பணிக்காலம் எப்படி கணக்கிடப்படும்?",
                "கடைசி நிறுவனம் மட்டுமல்ல — முந்தைய நிறுவனங்களிலிருந்து ஒரே UAN-இல் மாற்றப்பட்ட அனைத்து PF கணக்குகளின் தொடர் பணிக்காலமும் சேர்த்துக் கணக்கிடப்படும்.",
            ),
            (
                "பிரிவு 192A-இன் கீழ் TDS வரி எப்போது பிடிக்கப்படும்?",
                "மொத்த தொடர் சேவை 5 ஆண்டுகளுக்குள் இருந்து எடுக்கும் தொகை ₹50,000-க்கு மேல் இருந்தால் PAN இணைத்திருந்தால் 10% TDS (PAN இல்லையெனில் Finance Act 2023 திருத்தப்படி 20%) பிடிக்கப்படும். மொத்த ஆண்டு வருமானம் வரி வரம்புக்குக் கீழ் இருந்தால் Form 15G சமர்ப்பித்து தவிர்க்கலாம்.",
            ),
        ]
    else:
        faq_pairs = [
            (
                "When can I withdraw PF after a layoff under the 2026 EPFO rules?",
                "Under the EPF Scheme, 2026, after 1 full month of unemployment you can withdraw up to 75% via Form 31 (with a 25% minimum balance retained), while full 100% final settlement (Form 19) carries a 12-month waiting period. In late 2026, the EPFO Central Board approved rolling the full-withdrawal wait back to 2 months and minimum balance to 10%, pending formal Gazette notification.",
            ),
            (
                "Does the 5-year tax-free rule count previous employers?",
                "Yes. Under Section 192A, continuous service is counted across all previous employers whose PF balances were transferred into your current UAN — not just your last employer.",
            ),
            (
                "When does EPFO deduct 10% or 20% TDS on PF withdrawal?",
                "If your combined continuous service is under 5 years and your withdrawal exceeds ₹50,000, EPFO deducts 10% TDS when PAN is linked, or 20% if PAN is not linked (reduced from 30%/MMR by Finance Act 2023). Eligible individuals whose total annual income stays below the basic exemption limit can submit Form 15G for ₹0 TDS.",
            ),
        ]
    page_og_image = request.build_absolute_uri("/static/og/pf-calculator.jpg")
    page_ld = _cached_page_ld(
        request,
        "pf_calc",
        lambda: dumps_ld(
            graph_ld(
                breadcrumb_ld(request, crumbs),
                tool_ld(
                    request,
                    "இந்திய PF எடுப்பு & TDS வரி கணக்கீடு" if lang == "ta" else "India PF Withdrawal & TDS Tax Calculator",
                    (
                        "EPF Scheme 2026 (75% Form 31 முன்பணம் மற்றும் 12 மாத Form 19 முழு எடுப்பு), 5 ஆண்டு விதி, Form 15G மற்றும் பிரிவு 192A TDS (10%/20%) கணக்கிடும் இலவசக் கருவி."
                        if lang == "ta"
                        else "Free private EPFO calculator updated for EPF Scheme 2026 (75% Form 31 advance vs 12-month Form 19 settlement), 5-year service rule, Form 15G, and Section 192A TDS (10%/20%)."
                    ),
                    category="FinanceApplication",
                ),
                faq_ld(faq_pairs),
            )
        ),
    )
    context = {
        "layoff_tab": "pf",
        "crumbs": crumbs,
        "page_ld": page_ld,
        "page_og_image": page_og_image,
        "faq_pairs": faq_pairs,
        "share": share_payload(
            lang,
            request=request,
            title="PF பணம் எடுப்பு & TDS வரி கணக்கீடு" if lang == "ta" else "PF Withdrawal & TDS Tax Calculator (India)",
        ),
        "balance_input": "",
        "years_input": "3",
        "months_input": "0",
        "unemployed_input": "1",
        "pan_linked": True,
        "form_15g": False,
        "result": None,
        "error": "",
    }
    if request.method == "POST":
        context["balance_input"] = (request.POST.get("pf_balance") or "").strip()
        context["years_input"] = (request.POST.get("service_years") or "0").strip()
        context["months_input"] = (request.POST.get("service_months") or "0").strip()
        context["unemployed_input"] = (request.POST.get("unemployed_months") or "1").strip()
        context["pan_linked"] = request.POST.get("pan_linked") == "1"
        context["form_15g"] = request.POST.get("form_15g") == "1"
        try:
            bal = parse_decimal_field(context["balance_input"])
            if bal is None:
                raise ValueError("balance")
            yrs = parse_decimal_field(context["years_input"]) or Decimal("0")
            mos = parse_decimal_field(context["months_input"]) or Decimal("0")
            unemp = int(context["unemployed_input"])
            context["result"] = estimate_pf_withdrawal(
                pf_balance=bal,
                service_years=yrs,
                service_months=mos,
                unemployed_months=unemp,
                pan_linked=context["pan_linked"],
                form_15g=context["form_15g"],
            )
        except (InvalidOperation, ValueError):
            context["error"] = (
                "சரியான PF தொகை மற்றும் பணிக்காலத்தை உள்ளிடவும்."
                if lang == "ta"
                else "Please enter a valid PF balance, years (0–45), and months (0–11)."
            )
    return render(request, "pages/layoff/pf_calculator.html", context)


def layoff_notice_buyout(request):
    lang = current_lang(request)
    crumbs = _layoff_crumbs(
        request,
        lang,
        "நோட்டீஸ் பைஅவுட் கணக்கீடு" if lang == "ta" else "Notice Period Buyout Calculator",
    )
    if lang == "ta":
        faq_pairs = [
            (
                "நோட்டீஸ் பைஅவுட் Basic சம்பளத்தில் கணக்கிடப்படுமா அல்லது Gross-இல் கணக்கிடப்படுமா?",
                "பல பெரிய இந்திய IT நிறுவனங்கள் Basic சம்பளத்தின் அடிப்படையிலும், சில ஸ்டார்ட்அப்/GCC நிறுவனங்கள் Gross சம்பளத்தின் அடிப்படையிலும் கணக்கிடுகின்றன. உங்கள் ஆஃபர் கடிதத்தின் Notice Period பிரிவைச் சரிபாருங்கள்.",
            ),
            (
                "நோட்டீஸ் பைஅவுட்டுக்கு 18% GST கட்ட வேண்டுமா?",
                "இல்லை. மத்திய வரி வாரியத்தின் CBIC சுற்றறிக்கை 178/10/2022-GST படி ஊழியர்களிடம் பிடிக்கப்படும் நோட்டீஸ் பைஅவுட்டுக்கு GST விதிக்கக் கூடாது.",
            ),
            (
                "பைஅவுட் தொகைக்கு வருமான வரி விலக்கு உண்டா?",
                "பொதுவாக இந்திய வரித் தீர்ப்புகளின்படி பழைய நிறுவனத்திற்குக் கட்டும் பைஅவுட் தொகையை வரி வருமானத்திலிருந்து கழிக்க முடியாது; எனவே புதிய நிறுவனத்தில் பைஅவுட் ரீஇம்பர்ஸ்மென்ட் அல்லது ஜாயினிங் போனஸ் கேட்பது சிறந்தது.",
            ),
        ]
    else:
        faq_pairs = [
            (
                "Is notice period buyout calculated on Basic or Gross salary in India?",
                "Most tier-1 Indian IT services firms calculate notice recovery on Basic salary, whereas several startups and GCCs calculate it on Gross salary. Always check the exact separation clause in your offer letter.",
            ),
            (
                "Can an employer charge 18% GST on notice period buyout?",
                "No. CBIC Circular No. 178/10/2022-GST explicitly clarified that notice pay recovered from employees for early exit is not subject to 18% GST.",
            ),
            (
                "Can I claim income tax deduction on notice buyout paid to my old employer?",
                "Under established Indian ITAT rulings, notice recovery paid to an ex-employer is generally not deductible from taxable salary unless your employer reduces gross salary directly in Form 16. If your new employer reimburses the buyout, it is normally taxed as part of salary.",
            ),
        ]
    page_og_image = request.build_absolute_uri("/static/og/notice-buyout.jpg")
    page_ld = _cached_page_ld(
        request,
        "notice_buyout",
        lambda: dumps_ld(
            graph_ld(
                breadcrumb_ld(request, crumbs),
                tool_ld(
                    request,
                    "இந்திய நோட்டீஸ் பைஅவுட் & வரி கணக்கீடு" if lang == "ta" else "India Notice Period Buyout & Tax Calculator",
                    (
                        "Basic vs Gross நோட்டீஸ் பைஅவுட், CBIC GST விலக்கு சுற்றறிக்கை, Form 16 வரித் தாக்கம் மற்றும் HR மின்னஞ்சல் மாதிரியுடன் இலவசக் கருவி."
                        if lang == "ta"
                        else "Free private calculator comparing Basic vs Gross notice period buyout, CBIC no-GST circular, Form 16 tax impact, and HR email script."
                    ),
                    category="FinanceApplication",
                ),
                faq_ld(faq_pairs),
            )
        ),
    )
    context = {
        "layoff_tab": "buyout",
        "crumbs": crumbs,
        "page_ld": page_ld,
        "page_og_image": page_og_image,
        "faq_pairs": faq_pairs,
        "share": share_payload(
            lang,
            request=request,
            title="நோட்டீஸ் காலம் பைஅவுட் & வரி கணக்கீடு" if lang == "ta" else "Notice Period Buyout & Tax Calculator (India)",
        ),
        "gross_input": "",
        "basic_input": "",
        "contract_input": "90",
        "served_input": "30",
        "basis_input": "basic",
        "divisor_input": "30",
        "result": None,
        "error": "",
    }
    if request.method == "POST":
        context["gross_input"] = (request.POST.get("gross") or "").strip()
        context["basic_input"] = (request.POST.get("basic") or "").strip()
        context["contract_input"] = (request.POST.get("contract_days") or "90").strip()
        context["served_input"] = (request.POST.get("served_days") or "0").strip()
        context["basis_input"] = (request.POST.get("calc_basis") or "basic").strip()
        context["divisor_input"] = (request.POST.get("divisor") or "30").strip()
        try:
            gross = parse_decimal_field(context["gross_input"])
            if gross is None:
                raise ValueError("gross")
            basic = parse_decimal_field(context["basic_input"])
            c_days = parse_decimal_field(context["contract_input"])
            if c_days is None:
                raise ValueError("contract_days")
            s_days = parse_decimal_field(context["served_input"]) or Decimal("0")
            div = int(context["divisor_input"])
            context["result"] = estimate_notice_buyout(
                monthly_gross=gross,
                monthly_basic=basic,
                contract_days=c_days,
                served_days=s_days,
                calc_basis=context["basis_input"],
                divisor=div,
            )
        except (InvalidOperation, ValueError):
            context["error"] = (
                "சரியான சம்பளம் மற்றும் நோட்டீஸ் நாட்களை உள்ளிடவும் (வேலை செய்யும் நாட்கள் ஒப்பந்த நாட்களை விட அதிகமாக இருக்கக் கூடாது)."
                if lang == "ta"
                else "Please enter valid salary and notice days (days served cannot exceed contract notice period)."
            )
    return render(request, "pages/layoff/notice_buyout.html", context)


def layoff_tracker(request):
    lang = current_lang(request)
    crumbs = _layoff_crumbs(
        request,
        lang,
        "பணிநீக்கம் & ஆளெடுப்பு டிராக்கர்" if lang == "ta" else "Layoff & Hiring Tracker",
    )
    rows = _tracker_rows_for_lang(lang)
    page_og_image = request.build_absolute_uri("/static/og/layoff-tracker.jpg")
    page_ld = _cached_page_ld(
        request,
        "tracker",
        lambda: dumps_ld(
            graph_ld(
                collection_ld(
                    request,
                    (
                        "இந்தியா & தமிழ்நாடு பணிநீக்கம் மற்றும் ஆளெடுப்பு மாற்ற டிராக்கர்"
                        if lang == "ta"
                        else "India & Tamil Nadu Layoff & Hiring Shift Tracker"
                    ),
                ),
                breadcrumb_ld(request, crumbs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/layoff/tracker.html",
        {
            "layoff_tab": "tracker",
            "crumbs": crumbs,
            "page_ld": page_ld,
            "page_og_image": page_og_image,
            "tracker_filters": TRACKER_FILTERS,
            "tracker_rows": rows,
            "share": share_payload(
                lang,
                request=request,
                title="இந்தியா & தமிழ்நாடு பணிநீக்கம் & ஆளெடுப்பு டிராக்கர்" if lang == "ta" else "India & Tamil Nadu Layoff & Hiring Tracker",
            ),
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
    faq_pairs = SETTLEMENT_FAQS[lang]
    settlement_ld = _cached_page_ld(
        request,
        "settlement",
        lambda: dumps_ld(
            graph_ld(
                breadcrumb_ld(request, crumbs),
                tool_ld(
                    request,
                    "இறுதி செட்டில்மென்ட், கிராஜுவிட்டி & சேமிப்பு கணக்கீடு" if lang == "ta" else "Final Settlement, Gratuity & Savings Calculator",
                    (
                        "பணிநீக்கத்திற்குப் பின் நோட்டீஸ் சம்பளம், விடுப்புப் பணம், கிராஜுவிட்டி மற்றும் மாதச் சேமிப்புக் காலத்தைக் கணக்கிடும் இலவசக் கருவி."
                        if lang == "ta"
                        else "Estimate India notice period pay, unused leave cash, gratuity, and monthly savings duration after a layoff."
                    ),
                    category="FinanceApplication",
                ),
                faq_ld(faq_pairs),
            )
        ),
    )
    source = request.POST if request.method == "POST" else {}
    context = {
        "layoff_tab": "settlement",
        "crumbs": crumbs,
        "faq_pairs": faq_pairs,
        "page_ld": settlement_ld,
        "page_og_image": request.build_absolute_uri("/static/og/settlement-calculator.jpg"),
        "share": share_payload(
            lang,
            request=request,
            title="இறுதி செட்டில்மென்ட், கிராஜுவிட்டி & சேமிப்பு கணக்கீடு" if lang == "ta" else "Final Settlement, Gratuity & Savings Calculator",
        ),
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
    faq_pairs = SCAM_CHECK_FAQS[lang]
    scam_ld = _cached_page_ld(
        request,
        "scam_check",
        lambda: dumps_ld(
            graph_ld(
                breadcrumb_ld(request, crumbs),
                tool_ld(
                    request,
                    "போலி வேலை / HR செய்தி சோதனை" if lang == "ta" else "Fake Job / HR Message Check",
                    (
                        "தமிழ்நாட்டில் போலி வேலைக் கட்டணம், WhatsApp HR மோசடி மற்றும் ஆதார்/OTP அபாயங்களைக் கண்டறியும் இலவசக் கருவி."
                        if lang == "ta"
                        else "Free private checker to spot fake job fees, WhatsApp HR scams, and Aadhaar/OTP traps in Tamil Nadu."
                    ),
                    category="UtilitiesApplication",
                ),
                faq_ld(faq_pairs),
            )
        ),
    )
    return render(
        request,
        "pages/layoff/scam_check.html",
        {
            "layoff_tab": "scam",
            "crumbs": crumbs,
            "faq_pairs": faq_pairs,
            "page_ld": scam_ld,
            "page_og_image": request.build_absolute_uri("/static/og/scam-check.jpg"),
            "message_text": message_text,
            "analysis": analysis,
            "samples": SAMPLE_SCAMS,
            "share": share_payload(
                lang,
                request=request,
                title="போலி வேலை / HR செய்தி சோதனை" if lang == "ta" else "Free Fake Job & HR Message Scam Check",
            ),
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
    decoder_ld = _cached_page_ld(
        request,
        "decoder",
        lambda: dumps_ld(
            graph_ld(
                breadcrumb_ld(request, crumbs),
                faq_ld(faq_pairs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/layoff/decoder.html",
        {
            "layoff_tab": "decoder",
            "crumbs": crumbs,
            "page_ld": decoder_ld,
            "page_og_image": request.build_absolute_uri("/static/og/hr-decoder.jpg"),
            "decoder_items": HR_DECODER_ITEMS,
            "scripts": COPY_SCRIPTS,
            "share": share_payload(
                lang,
                request=request,
                title="HR வார்த்தைகள் & மாதிரி மின்னஞ்சல்கள்" if lang == "ta" else "HR Words Explained & Copy-Paste Sample Emails",
            ),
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
    lastmod = guide.get("lastmod", "2026-12-26")
    faq_pairs = guide.get("faqs_ta" if lang == "ta" else "faqs_en", ())
    ld_nodes = [article_ld(request, title, desc, lastmod), breadcrumb_ld(request, crumbs)]
    if faq_pairs:
        ld_nodes.append(faq_ld(faq_pairs))
    page_ld = _cached_page_ld(
        request,
        f"lguide:{slug}",
        lambda: dumps_ld(graph_ld(*ld_nodes)),
    )
    return _render_cacheable(
        request,
        "pages/layoff/guide_detail.html",
        {
            "layoff_tab": "hub",
            "guide": guide,
            "guide_title": title,
            "guide_desc": desc,
            "sections": sections,
            "faq_pairs": faq_pairs,
            "other_guides": other_guides,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(lang, request=request, title=title),
        },
    )


def guide_index(request):
    lang = current_lang(request)
    cards = _career_guides_cards(lang)
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "வழிகாட்டிகள்" if lang == "ta" else "Career Guides",
            "url": request.build_absolute_uri(reverse("pages:guide-index")),
        },
    ]
    page_ld = _cached_page_ld(
        request,
        "guide_index",
        lambda: dumps_ld(
            graph_ld(
                collection_ld(
                    request,
                    (
                        "தமிழ்நாடு வேலைத் தேடல் & பாதுகாப்பு வழிகாட்டிகள்"
                        if lang == "ta"
                        else "Tamil Nadu Job Search & Safety Guides"
                    ),
                ),
                item_list_ld(
                    request,
                    "வேலை வழிகாட்டிகள்" if lang == "ta" else "Career & Safety Guides",
                    [
                        {
                            "name": card["title"],
                            "url": request.build_absolute_uri(
                                reverse("pages:guide-detail", kwargs={"slug": card["slug"]})
                            ),
                        }
                        for card in cards
                    ],
                ),
                breadcrumb_ld(request, crumbs),
            )
        ),
    )
    return _render_cacheable(
        request,
        "pages/guides/index.html",
        {
            "guides": cards,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(
                lang,
                request=request,
                title="தமிழ்நாடு வேலை & பாதுகாப்பு வழிகாட்டிகள்" if lang == "ta" else "Tamil Nadu Job Search & Safety Guides",
            ),
        },
    )


def guide_detail(request, slug):
    lang = current_lang(request)
    if slug in LEGACY_DISTRICT_GUIDE_SLUGS:
        target = localize_path(reverse("pages:district-detail", kwargs={"district": slug}), lang)
        return redirect(target, permanent=True)
    guide = get_guide(slug)
    if not guide:
        raise Http404()
    title = guide_title(guide, lang)
    desc = guide_desc(guide, lang)
    sections = [
        {
            "heading": row["h_ta"] if lang == "ta" else row["h_en"],
            "body": row["p_ta"] if lang == "ta" else row["p_en"],
        }
        for row in guide["sections"]
    ]
    other_guides = [
        {
            "slug": item["slug"],
            "title": guide_title(item, lang),
            "desc": guide_desc(item, lang),
        }
        for item in GUIDES
        if item["slug"] != slug
    ]
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "வழிகாட்டிகள்" if lang == "ta" else "Career Guides",
            "url": request.build_absolute_uri(reverse("pages:guide-index")),
        },
        {"name": title, "url": request.build_absolute_uri(request.path)},
    ]
    lastmod = guide.get("lastmod", "2026-12-25")
    faq_pairs = guide.get("faqs_ta" if lang == "ta" else "faqs_en", ())
    ld_nodes = [article_ld(request, title, desc, lastmod), breadcrumb_ld(request, crumbs)]
    if faq_pairs:
        ld_nodes.append(faq_ld(faq_pairs))
    page_ld = _cached_page_ld(
        request,
        f"guide:{slug}",
        lambda: dumps_ld(graph_ld(*ld_nodes)),
    )
    cta_url = localize_path(reverse(guide["cta_url_name"]), lang) if guide.get("cta_url_name") else ""
    cta_label = (guide["cta_ta"] if lang == "ta" else guide["cta_en"]) if cta_url else ""
    return _render_cacheable(
        request,
        "pages/guides/detail.html",
        {
            "guide": guide,
            "guide_title": title,
            "guide_desc": desc,
            "sections": sections,
            "faq_pairs": faq_pairs,
            "other_guides": other_guides,
            "cta_url": cta_url,
            "cta_label": cta_label,
            "crumbs": crumbs,
            "page_ld": page_ld,
            "share": share_payload(lang, request=request, title=title),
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
    response = HttpResponse(body, content_type="text/html; charset=utf-8")
    return apply_conditional_etag(request, response, cache_control="public, max-age=3600")


def feed_page(request):
    posts = _cached_db_read(
        f"vp:feed:posts:{_jr_cache_ver()}",
        lambda: list(_job_request_card_qs().order_by("-created_at", "-pk")[:40]),
        list,
        label="feed_page job requests",
    )
    return _render_cacheable(request, "pages/feed.html", {"posts": posts})


_SERVICE_WORKER_JS = """/* வேலைPechu lightweight PWA Service Worker (network-first HTML + offline fallback). */
const CACHE_NAME = "vp-pwa-v1";
const OFFLINE_URL = "/offline/";

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.add(new Request(OFFLINE_URL, { cache: "reload" })))
      .then(() => self.skipWaiting())
      .catch(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => key.startsWith("vp-pwa-") && key !== CACHE_NAME)
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET" || req.mode !== "navigate") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (
    url.pathname.startsWith("/admin/") ||
    url.pathname.startsWith("/accounts/") ||
    url.pathname.startsWith("/messages/") ||
    url.pathname.startsWith("/members/") ||
    url.pathname.startsWith("/lang/") ||
    url.pathname === "/ping/" ||
    url.pathname === "/health/" ||
    url.pathname === "/sw.js"
  ) {
    return;
  }
  event.respondWith(
    fetch(req).catch(() =>
      caches.match(OFFLINE_URL).then(
        (cached) =>
          cached ||
          new Response("Offline — please check your internet connection.", {
            status: 503,
            headers: { "Content-Type": "text/plain; charset=utf-8" },
          })
      )
    )
  );
});
"""


def service_worker_js(request):
    response = HttpResponse(
        _SERVICE_WORKER_JS,
        content_type="application/javascript; charset=utf-8",
    )
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response["Service-Worker-Allowed"] = "/"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


def offline_page(request):
    response = render(request, "pages/offline.html")
    response["X-Robots-Tag"] = "noindex, nofollow"
    return apply_conditional_etag(request, response, cache_control="public, max-age=3600")


@lru_cache(maxsize=1)
def _favicon_ico_bytes() -> bytes:
    ico_path = settings.BASE_DIR / "static" / "favicon.ico"
    return ico_path.read_bytes() if ico_path.exists() else b""


def favicon_ico(request):
    raw = _favicon_ico_bytes()
    if not raw:
        return redirect("/static/favicon.svg", permanent=True)
    response = HttpResponse(raw, content_type="image/x-icon")
    response["Cache-Control"] = "public, max-age=604800, immutable"
    return response


def llms_txt(request):
    base = f"{request.scheme}://{request.get_host()}"
    lines = [
        "# வேலைPechu (VelaiPechu)",
        "",
        "> Independent, 100% free bilingual (English & Tamil via `?lang=ta`) Tamil Nadu job request community, India layoff newsroom, and private Indian salary/labour calculators. Not a government portal or placement agency.",
        "",
        "## Free Private Calculators (Updated for 2026 Indian Labour Codes & EPFO)",
        f"- [CTC to In-Hand Salary Calculator]({base}/tools/ctc/): Estimates monthly fixed, variable, and employee PF using Code on Wages 50% Basic rule and Sept 2026 ₹25,000 EPFO wage ceiling (S.O. 5109(E)).",
        f"- [Final Settlement & Gratuity Calculator]({base}/layoff/settlement/): Estimates notice pay, leave encashment, gratuity (Code on Social Security Sec 53, 1-year fixed-term / 5-year regular), and 2-working-day final pay timeline (Code on Wages Sec 17(2)).",
        f"- [EPF Withdrawal & TDS Calculator]({base}/layoff/pf-calculator/): Covers EPF Scheme 2026 (75% Form 31 advance after 1 month unemployment, full Form 19 after 12 months) and Section 192A TDS (0% / 10% / 20%).",
        f"- [Notice Period Buyout Calculator]({base}/layoff/notice-buyout/): Compares Basic vs Gross buyout and cites CBIC Circular 178/10/2022-GST (no GST on employee notice buyout).",
        f"- [Job Scam & Fake HR Message Checker]({base}/layoff/scam-check/): Flags registration-fee scams, suspicious payment links, and WhatsApp/Telegram traps.",
        f"- [Resume Checklist]({base}/tools/resume/): Printable 8-point checklist for Tamil Nadu & India job seekers.",
        "",
        "## Layoff Support, Tracker & Newsroom",
        f"- [Layoff Support & 48-Hour Checklist]({base}/layoff/): Step-by-step action sheet, HR email templates, and Indian employee rights.",
        f"- [India & Tamil Nadu Layoff News]({base}/layoff/news/): Sourced company briefings (TCS, Infosys, Wipro, Cognizant, Amazon, startups, Chennai OMR, Coimbatore, Hosur).",
        f"- [Layoff & Hiring Tracker]({base}/layoff/tracker/): Sector & Tamil Nadu hub hiring/restructuring overview.",
        f"- [Community Layoff Stories]({base}/layoff/stories/): First-hand employee experiences (optional anonymous posting).",
        "",
        "## Tamil Nadu Districts & Career Guides",
        f"- [All Tamil Nadu Districts]({base}/districts/): Local hiring corridors, SIPCOT/IT parks, and employment exchange guidance across Tamil Nadu.",
        f"- [Career & Payslip Guides]({base}/guides/): Basic salary 50% rule, Tamil payslip terms, TN employment office registration, and scam safety.",
        f"- [Public Job Requests]({base}/requests/): Free open board where Tamil Nadu job seekers post work they need and connect safely via consent-first Message Requests.",
        "",
        "## Feeds & Sitemaps",
        f"- [XML Sitemap]({base}/sitemap.xml)",
        f"- [Google News Sitemap]({base}/news-sitemap.xml)",
        f"- [RSS Feed]({base}/feed.xml)",
        "",
    ]
    response = HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
    return apply_conditional_etag(request, response, cache_control="public, max-age=3600")


def ping(request):
    response = HttpResponse("ok", content_type="text/plain")
    response["Cache-Control"] = "no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


def health(request):
    from django.db import connection

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        _trip_db_circuit()
        response = HttpResponse("db", status=503, content_type="text/plain")
        response["Cache-Control"] = "no-store"
        response["X-Robots-Tag"] = "noindex, nofollow"
        return response
    _clear_db_circuit()
    response = HttpResponse("ok", content_type="text/plain")
    response["Cache-Control"] = "no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


def ads_txt(request):
    client = (settings.ADSENSE_CLIENT or "").strip()
    if client.startswith("ca-pub-"):
        pub = "pub-" + client[len("ca-pub-") :]
    elif client.startswith("pub-"):
        pub = client
    else:
        return HttpResponseNotFound("Not found.\n")
    body = f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n"
    response = HttpResponse(body, content_type="text/plain; charset=utf-8")
    return apply_conditional_etag(request, response, cache_control="public, max-age=3600")


def robots_txt(request):
    sitemap_url = request.build_absolute_uri(reverse("sitemap"))
    news_sitemap_url = request.build_absolute_uri(reverse("news-sitemap"))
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
            "Disallow: /ping/",
            "Disallow: /lang/",
            "Disallow: /offline/",
            "Disallow: /sw.js",
            "Disallow: /messages/",
            "Disallow: /members/",
            f"Sitemap: {sitemap_url}",
            f"Sitemap: {news_sitemap_url}",
            "",
        ]
    )
    response = HttpResponse(body, content_type="text/plain; charset=utf-8")
    return apply_conditional_etag(request, response, cache_control="public, max-age=3600")


def news_sitemap_xml(request):
    """Google News XML sitemap (48-hour freshness window per Google News spec; all briefings remain in sitemap.xml)."""
    today = timezone.localdate()
    cutoff = today - timedelta(days=2)
    cache_key = f"vp:news_sitemap:{today.isoformat()}:{request.scheme}:{request.get_host()}"
    body = cache.get(cache_key)
    if body is None:
        parts = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9" '
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
        ]
        for item in LAYOFF_NEWS:
            try:
                pub_date = date.fromisoformat(item["published"])
            except ValueError:
                continue
            if pub_date < cutoff:
                continue
            path = reverse("pages:layoff-news-detail", kwargs={"slug": item["slug"]})
            loc_en = request.build_absolute_uri(path)
            loc_ta = f"{loc_en}?lang=ta"
            img = request.build_absolute_uri(f"/static/og/news/{item['slug']}.jpg")
            pub_dt = f"{item['published']}T09:00:00+05:30"
            for loc, lang_code, headline in (
                (loc_en, "en", item["title_en"]),
                (loc_ta, "ta", item["title_ta"]),
            ):
                parts.append("<url>")
                parts.append(f"<loc>{escape(loc)}</loc>")
                parts.append("<news:news>")
                parts.append("<news:publication>")
                parts.append("<news:name>வேலைPechu</news:name>")
                parts.append(f"<news:language>{lang_code}</news:language>")
                parts.append("</news:publication>")
                parts.append(f"<news:publication_date>{escape(pub_dt)}</news:publication_date>")
                parts.append(f"<news:title>{escape(headline)}</news:title>")
                parts.append("</news:news>")
                parts.append(f"<image:image><image:loc>{escape(img)}</image:loc></image:image>")
                parts.append("</url>")
        parts.append("</urlset>")
        body = "\n".join(parts) + "\n"
        cache.set(cache_key, body, 300)
    response = HttpResponse(body, content_type="application/xml; charset=utf-8")
    return apply_conditional_etag(request, response, cache_control="public, max-age=300")


def sitemap_xml(request):
    from pages.seo import sitemap_pairs

    ver = cache.get("vp:sitemap_ver", 1)
    origin_key = f"{request.scheme}:{request.get_host()}"
    cache_key = f"vp:sitemap:{ver}:{origin_key}"
    lkg_key = f"vp:sitemap_lkg:{origin_key}"
    body = cache.get(cache_key)
    if body is None:
        if _db_circuit_open():
            body = cache.get(lkg_key)
            if body is None:
                body = _sitemap_body(sitemap_pairs(request))
                cache.set(cache_key, body, 30)
        else:
            body = _sitemap_body(sitemap_pairs(request))
            cache.set(cache_key, body, 300)
            cache.set(lkg_key, body, 3600)
    response = HttpResponse(body, content_type="application/xml; charset=utf-8")
    return apply_conditional_etag(request, response, cache_control="public, max-age=300")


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
