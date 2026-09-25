import json
from datetime import timedelta

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from listings.choices import Category, District, ListingType
from listings.models import WalkIn


def _filters(request):
    district_values = {value for value, _label in District.choices}
    category_values = {value for value, _label in Category.choices}
    type_values = {value for value, _label in ListingType.choices}
    district = request.GET.get("district", "")
    category = request.GET.get("category", "")
    listing_type = request.GET.get("type", "")
    if district not in district_values:
        district = ""
    if category not in category_values:
        category = ""
    if listing_type not in type_values:
        listing_type = ""
    return district, category, listing_type


def filter_context(request):
    district, category, listing_type = _filters(request)
    return {
        "districts": District.choices,
        "categories": Category.choices,
        "listing_types": ListingType.choices,
        "selected_district": district,
        "selected_category": category,
        "selected_type": listing_type,
    }


def index(request):
    district, category, listing_type = _filters(request)
    qs = WalkIn.objects.public()
    if district:
        qs = qs.filter(district=district)
    if category:
        qs = qs.filter(category=category)
    if listing_type:
        qs = qs.filter(listing_type=listing_type)
    qs = qs.order_by("-last_verified", "-pk")
    page_obj = Paginator(qs, 10).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    context = filter_context(request)
    context.update({"page_obj": page_obj, "query_no_page": params.urlencode()})
    return render(request, "listings/index.html", context)


def detail(request, slug):
    listing = get_object_or_404(WalkIn.objects.public(), slug=slug)
    description = " ".join((listing.notes_en or listing.notes_ta or "").split())
    if not description:
        district = listing.get_district_display().split(" / ")[0]
        description = (
            f"{listing.title} at {listing.company_name} in {listing.city_text}, {district}, Tamil Nadu. "
            "Check the company website. This site does not take applications."
        )
    payload = {
        "@context": "https://schema.org",
        "@type": "JobPosting",
        "title": listing.title,
        "description": description[:5000],
        "datePosted": listing.created_at.date().isoformat(),
        "validThrough": (listing.last_verified + timedelta(days=30)).isoformat(),
        "directApply": False,
        "hiringOrganization": {
            "@type": "Organization",
            "name": listing.company_name,
            "sameAs": listing.apply_url,
        },
        "jobLocation": {
            "@type": "Place",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": listing.city_text,
                "addressRegion": "Tamil Nadu",
                "addressCountry": "IN",
            },
        },
        "url": request.build_absolute_uri(listing.get_absolute_url()),
    }
    job_ld = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    return render(request, "listings/detail.html", {"listing": listing, "job_ld": job_ld})
