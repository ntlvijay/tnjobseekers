from django.contrib import admin

from listings.models import WalkIn


@admin.register(WalkIn)
class WalkInAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company_name",
        "district",
        "last_verified",
        "is_published",
        "needs_review",
    )
    list_filter = ("district", "category", "is_published", "needs_review")
    search_fields = ("title", "company_name", "city_text")
    readonly_fields = ("slug", "created_at", "updated_at")
    date_hierarchy = "last_verified"
    fieldsets = (
        (None, {"fields": ("title", "slug", "company_name", "source_name")}),
        ("Place", {"fields": ("district", "city_text")}),
        (
            "Listing",
            {
                "fields": (
                    "category",
                    "listing_type",
                    "apply_url",
                    "walk_in_date",
                    "last_verified",
                )
            },
        ),
        ("Notes", {"fields": ("notes_ta", "notes_en")}),
        (
            "Publishing",
            {
                "fields": (
                    "is_published",
                    "needs_review",
                    "reviewed_ok",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
