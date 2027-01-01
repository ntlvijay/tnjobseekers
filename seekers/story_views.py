"""Views for user-submitted Layoff Stories + public comments & supportive reactions."""

import logging
from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import DatabaseError, IntegrityError, transaction
from django.db.models import Count, Prefetch, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.cache import patch_vary_headers
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from listings.choices import District
from moderation.models import ContentReport
from moderation.ratelimit import allow_rate
from pages.cache_utils import cached_first_page, db_circuit_open, story_cache_ver, trip_db_circuit
from pages.language import current_lang
from pages.share import share_payload
from pages.seo import (
    SITE_NAME,
    breadcrumb_ld,
    choice_label,
    collection_ld as build_collection_ld,
    dumps_ld,
    graph_ld,
    localize_path,
    origin,
)
from seekers.forms import LayoffStoryForm, ReportForm, StoryCommentForm
from seekers.models import (
    STORY_REACTION_EMOJIS,
    LayoffStory,
    StoryComment,
    StoryReaction,
)
from seekers.thread import relative_time

logger = logging.getLogger(__name__)
_AUTHOR_DEFER = ("author__password", "author__email", "author__last_login", "author__date_joined")


def _say(request, en, ta):
    return ta if current_lang(request) == "ta" else en


def _story_crumbs(request, lang, current_name=None):
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {
            "name": "பணிநீக்க உதவி" if lang == "ta" else "Layoff Support",
            "url": request.build_absolute_uri(reverse("pages:layoff-hub")),
        },
        {
            "name": "பணிநீக்கக் கதைகள்" if lang == "ta" else "Layoff Stories",
            "url": request.build_absolute_uri(reverse("stories:list")),
        },
    ]
    if current_name:
        crumbs.append({"name": current_name, "url": request.build_absolute_uri(request.path)})
    return crumbs


def _story_share_payload(request, story, lang):
    url = request.build_absolute_uri(localize_path(story.get_absolute_url(), lang))
    place = choice_label(story.get_district_display(), lang)
    if lang == "ta":
        text = f"{story.public_title} ({place}) — வேலைPechu பணிநீக்கக் கதை: {url}"
    else:
        text = f"{story.public_title} ({place}) — Read & support on வேலைPechu: {url}"
    return {
        "url": url,
        "title": story.public_title,
        "text": text,
        "social": text,
        "whatsapp": "https://api.whatsapp.com/send?text=" + quote(text),
        "linkedin": "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(url, safe=""),
    }


def _story_reactions_summary_from_rows(rows, user):
    counts = {emoji: 0 for emoji in STORY_REACTION_EMOJIS}
    mine = set()
    for row in rows:
        if row.emoji in counts:
            counts[row.emoji] += 1
            if user.is_authenticated and row.user_id == user.id:
                mine.add(row.emoji)
    labels = {
        "🤝": ("Stay strong", "உறுதியாக இருங்கள்"),
        "❤️": ("Support", "ஆதரவு"),
        "🙏": ("Helpful", "பயனுள்ளது"),
    }
    return [
        {
            "emoji": emoji,
            "count": counts[emoji],
            "mine": emoji in mine,
            "label_en": labels[emoji][0],
            "label_ta": labels[emoji][1],
        }
        for emoji in STORY_REACTION_EMOJIS
    ]


def _story_reactions_summary(story, user):
    return _story_reactions_summary_from_rows(story.reactions.all(), user)


def story_list(request):
    lang = current_lang(request)
    stage = (request.GET.get("stage") or "").strip()
    sector = (request.GET.get("sector") or "").strip()
    district = (request.GET.get("district") or "").strip()
    q = (request.GET.get("q") or "").strip()[:80]

    valid_stages = {val for val, _ in LayoffStory.Stage.choices}
    valid_sectors = {val for val, _ in LayoffStory.Sector.choices}
    valid_districts = {val for val, _ in District.choices}
    if stage not in valid_stages:
        stage = ""
    if sector not in valid_sectors:
        sector = ""
    if district not in valid_districts:
        district = ""

    is_default_page1 = (
        not stage
        and not sector
        and not district
        and not q
        and (request.GET.get("page") or "1") in {"", "1"}
    )
    if is_default_page1:
        page_obj = cached_first_page(
            f"vp:stories:p1:{story_cache_ver()}",
            lambda: (
                LayoffStory.objects.select_related("author")
                .defer(*_AUTHOR_DEFER)
                .annotate(
                    comment_count=Count("comments", distinct=True),
                    reaction_count=Count("reactions", distinct=True),
                )
                .order_by("-created_at", "-pk")
            ),
            per_page=12,
            label="story_list default page 1",
        )
    elif db_circuit_open():
        page_obj = Paginator([], 12).get_page(1)
    else:
        try:
            qs = (
                LayoffStory.objects.select_related("author")
                .defer(*_AUTHOR_DEFER)
                .annotate(
                    comment_count=Count("comments", distinct=True),
                    reaction_count=Count("reactions", distinct=True),
                )
                .order_by("-created_at", "-pk")
            )
            if stage:
                qs = qs.filter(stage=stage)
            if sector:
                qs = qs.filter(sector=sector)
            if district:
                qs = qs.filter(district=district)
            if q:
                for token in q.split()[:6]:
                    qs = qs.filter(
                        Q(title__icontains=token)
                        | Q(body__icontains=token)
                        | Q(company_or_sector__icontains=token)
                    )
            paginator = Paginator(qs, 12)
            page_obj = paginator.get_page(request.GET.get("page"))
            page_obj.object_list = list(page_obj.object_list)
        except DatabaseError:
            trip_db_circuit()
            logger.warning("story_list: database unavailable")
            page_obj = Paginator([], 12).get_page(1)
    params = request.GET.copy()
    params.pop("page", None)

    crumbs = _story_crumbs(request, lang)
    collection_ld = build_collection_ld(
        request,
        (
            "தமிழ்நாடு பணிநீக்கக் கதைகள் & சமூக ஆதரவு"
            if lang == "ta"
            else "Tamil Nadu Layoff Stories & Community Support"
        ),
        description=(
            "தமிழ்நாடு ஊழியர்களின் உண்மை பணிநீக்க அனுபவங்கள், PIP கதைகள் & பொது ஆதரவு."
            if lang == "ta"
            else "Real layoff stories, PIP experiences, and job comebacks shared across Tamil Nadu."
        ),
    )
    page_ld = dumps_ld(graph_ld(collection_ld, breadcrumb_ld(request, crumbs)))

    return render(
        request,
        "pages/layoff/stories_list.html",
        {
            "layoff_tab": "stories",
            "page_obj": page_obj,
            "stages": LayoffStory.Stage.choices,
            "sectors": LayoffStory.Sector.choices,
            "districts": District.choices,
            "selected_stage": stage,
            "selected_sector": sector,
            "selected_district": district,
            "search_q": q,
            "query_no_page": params.urlencode(),
            "crumbs": crumbs,
            "page_ld": page_ld,
            "page_og_image": request.build_absolute_uri("/static/og/layoff-stories.jpg"),
            "share": share_payload(
                lang,
                request=request,
                title="தமிழ்நாடு பணிநீக்கக் கதைகள் & சமூக ஆதரவு" if lang == "ta" else "Tamil Nadu Layoff Stories & Community Support",
            ),
        },
    )


def story_detail(request, slug):
    lang = current_lang(request)
    story = get_object_or_404(
        LayoffStory.objects.select_related("author").defer(*_AUTHOR_DEFER).prefetch_related("reactions"),
        slug=slug,
    )
    form = StoryCommentForm(request.POST or None)

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"{reverse('login')}?next={quote(request.path, safe='/')}")
        if not allow_rate(request, "story_comment"):
            form.add_error(
                None,
                _say(
                    request,
                    "Too many replies right now. Wait a minute and try again.",
                    "அதிக பதில்கள் அனுப்பப்பட்டுவிட்டன. ஒரு நிமிடம் கழித்து மீண்டும் முயலவும்.",
                ),
            )
        elif form.is_valid():
            comment = form.save(commit=False)
            comment.story = story
            comment.author = request.user
            parent_id = form.cleaned_data.get("parent")
            parent_obj = (
                StoryComment.objects.filter(pk=parent_id, story=story).only("id", "parent_id").first()
                if parent_id
                else None
            )
            comment.parent_id = (parent_obj.parent_id or parent_obj.pk) if parent_obj else None
            try:
                comment.save()
            except ValidationError as exc:
                if hasattr(exc, "message_dict"):
                    for field, errs in exc.message_dict.items():
                        for msg in errs:
                            form.add_error(field if field in form.fields else None, msg)
                else:
                    for msg in exc.messages:
                        form.add_error(None, msg)
            except DatabaseError:
                logger.warning("story_detail: failed to save comment on story %s", story.pk)
                form.add_error(
                    None,
                    _say(
                        request,
                        "Could not post your comment right now. Please try again shortly.",
                        "இப்போது உங்கள் கருத்தைப் பதிவிட முடியவில்லை. சிறிது நேரத்தில் மீண்டும் முயலவும்.",
                    ),
                )
            else:
                messages.success(
                    request,
                    _say(request, "Your comment has been posted.", "உங்கள் கருத்து பதிவிடப்பட்டது."),
                )
                return redirect(localize_path(story.get_absolute_url(), lang) + f"#story-comment-{comment.pk}")

    top_comments = list(
        story.comments.filter(parent__isnull=True)
        .select_related("author")
        .defer(*_AUTHOR_DEFER)
        .prefetch_related(
            Prefetch(
                "replies",
                queryset=StoryComment.objects.select_related("author")
                .defer(*_AUTHOR_DEFER)
                .order_by("created_at"),
            )
        )
        .order_by("created_at")
    )
    total_comments = sum(1 + len(c.replies.all()) for c in top_comments)

    def _pack(c):
        is_mine = request.user.is_authenticated and c.author_id == request.user.id
        return {
            "id": c.pk,
            "author_name": c.author_name,
            "initials": c.initials,
            "avatar": c.avatar_hex,
            "body": c.public_body,
            "created_iso": c.created_at.isoformat(),
            "created_label": relative_time(c.created_at, lang),
            "mine": is_mine,
            "delete_url": reverse("stories:comment-delete", args=[c.pk]) if is_mine else "",
            "report_url": reverse("stories:comment-report", args=[c.pk])
            if request.user.is_authenticated and not is_mine
            else "",
            "replies": [_pack(r) for r in c.replies.all()] if c.parent_id is None else [],
        }

    comment_nodes = [_pack(c) for c in top_comments]
    related_stories = list(
        LayoffStory.objects.select_related("author")
        .defer(*_AUTHOR_DEFER)
        .annotate(comment_count=Count("comments", distinct=True))
        .exclude(pk=story.pk)
        .order_by("-created_at")[:3]
    )

    crumbs = _story_crumbs(request, lang, story.public_title)
    url = request.build_absolute_uri(story.get_absolute_url())
    forum_ld = {
        "@context": "https://schema.org",
        "@type": "DiscussionForumPosting",
        "headline": story.public_title,
        "text": " ".join(story.public_body.split()),
        "url": url,
        "mainEntityOfPage": url,
        "datePublished": story.created_at.isoformat(),
        "dateModified": story.updated_at.isoformat(),
        "author": {"@type": "Person", "name": story.author_name},
        "commentCount": total_comments,
        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": f"{origin(request)}/"},
        "inLanguage": ["en", "ta"],
    }
    page_ld = dumps_ld(graph_ld(forum_ld, breadcrumb_ld(request, crumbs)))

    response = render(
        request,
        "pages/layoff/story_detail.html",
        {
            "layoff_tab": "stories",
            "story": story,
            "form": form,
            "comments": comment_nodes,
            "total_comments": total_comments,
            "reactions": _story_reactions_summary(story, request.user),
            "related_stories": related_stories,
            "story_share": _story_share_payload(request, story, lang),
            "crumbs": crumbs,
            "page_ld": page_ld,
            "page_og_image": request.build_absolute_uri("/static/og/layoff-stories.jpg"),
            "meta_summary": " ".join(story.public_body.split())[:155],
        },
    )
    response["Cache-Control"] = "private, no-cache"
    patch_vary_headers(response, ("Cookie",))
    return response


@login_required
@never_cache
def story_create(request):
    lang = current_lang(request)
    form = LayoffStoryForm(request.POST or None)
    if request.method == "POST":
        if not allow_rate(request, "story"):
            form.add_error(
                None,
                _say(
                    request,
                    "Too many stories posted right now. Please try again later.",
                    "அதிக பதிவுகள் அனுப்பப்பட்டுவிட்டன. சிறிது நேரம் கழித்து முயலவும்.",
                ),
            )
        elif form.is_valid():
            story = form.save(commit=False)
            story.author = request.user
            story.save()
            messages.success(
                request,
                _say(request, "Your layoff story is now live.", "உங்கள் பணிநீக்கக் கதை பதிவிடப்பட்டது."),
            )
            return redirect(localize_path(story.get_absolute_url(), lang))
    crumbs = _story_crumbs(request, lang, "கதையைப் பகிர்" if lang == "ta" else "Share Your Story")
    return render(
        request,
        "pages/layoff/story_form.html",
        {"layoff_tab": "stories", "form": form, "editing": False, "crumbs": crumbs},
    )


@login_required
@never_cache
def story_edit(request, slug):
    lang = current_lang(request)
    story = get_object_or_404(LayoffStory, slug=slug, author=request.user)
    form = LayoffStoryForm(request.POST or None, instance=story)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(
            request,
            _say(request, "Your story has been updated.", "உங்கள் கதை புதுப்பிக்கப்பட்டது."),
        )
        return redirect(localize_path(story.get_absolute_url(), lang))
    crumbs = _story_crumbs(request, lang, "கதையைத் திருத்துக" if lang == "ta" else "Edit Story")
    return render(
        request,
        "pages/layoff/story_form.html",
        {"layoff_tab": "stories", "form": form, "editing": True, "story": story, "crumbs": crumbs},
    )


@login_required
@never_cache
def story_delete(request, slug):
    lang = current_lang(request)
    story = get_object_or_404(LayoffStory, slug=slug, author=request.user)
    if request.method == "POST":
        story.delete()
        messages.success(
            request,
            _say(request, "Your story has been deleted.", "உங்கள் கதை நீக்கப்பட்டது."),
        )
        return redirect(localize_path(reverse("stories:list"), lang))
    return render(
        request,
        "requests/confirm_delete.html",
        {
            "heading_en": "Delete this layoff story?",
            "heading_ta": "இந்தப் பணிநீக்கக் கதையை நீக்கவா?",
            "label": story.public_title,
            "action": reverse("stories:delete", args=[story.slug]),
            "cancel": localize_path(story.get_absolute_url(), lang),
        },
    )


@require_POST
def story_react(request, slug):
    lang = current_lang(request)
    wants_json = "application/json" in (request.headers.get("Accept") or "")
    if not request.user.is_authenticated:
        if wants_json:
            response = JsonResponse({"ok": False, "error": "login_required"}, status=401)
            response["X-Robots-Tag"] = "noindex, follow"
            return response
        next_url = quote(reverse("stories:detail", args=[slug]), safe="/")
        return redirect(f"{reverse('login')}?next={next_url}")
    try:
        story = get_object_or_404(LayoffStory.objects.only("pk", "slug"), slug=slug)
        if not allow_rate(request, "story_react"):
            if wants_json:
                response = JsonResponse({"ok": False, "error": "rate_limited"}, status=429)
                response["Retry-After"] = "60"
                response["X-Robots-Tag"] = "noindex, follow"
                return response
            messages.error(
                request,
                _say(
                    request,
                    "Too many reactions right now. Wait a minute and try again.",
                    "அதிக எதிர்வினைகள் அனுப்பப்பட்டுவிட்டன. ஒரு நிமிடம் கழித்து மீண்டும் முயலவும்.",
                ),
            )
            return redirect(localize_path(story.get_absolute_url(), lang) + "#story-reactions")
        emoji = (request.POST.get("emoji") or "").strip()
        if emoji in {"❤", "♥️"}:
            emoji = "❤️"
        if emoji not in STORY_REACTION_EMOJIS:
            if wants_json:
                response = JsonResponse({"ok": False, "error": "invalid_emoji"}, status=400)
                response["X-Robots-Tag"] = "noindex, follow"
                return response
            return redirect(localize_path(story.get_absolute_url(), lang))
        deleted, _unused = StoryReaction.objects.filter(story=story, user=request.user, emoji=emoji).delete()
        if not deleted:
            try:
                StoryReaction.objects.create(story=story, user=request.user, emoji=emoji)
            except IntegrityError:
                pass
        if wants_json:
            rows = StoryReaction.objects.filter(story_id=story.pk).only("emoji", "user_id")
            response = JsonResponse({"ok": True, "reactions": _story_reactions_summary_from_rows(rows, request.user)})
            response["X-Robots-Tag"] = "noindex, follow"
            return response
    except DatabaseError:
        logger.warning("story_react: database unavailable for %s", slug)
        if wants_json:
            response = JsonResponse({"ok": False, "error": "unavailable"}, status=503)
            response["Retry-After"] = "30"
            response["X-Robots-Tag"] = "noindex, follow"
            return response
        messages.error(
            request,
            _say(
                request,
                "Could not update reaction right now. Please try again shortly.",
                "இப்போது எதிர்வினையைப் புதுப்பிக்க முடியவில்லை. சிறிது நேரத்தில் மீண்டும் முயலவும்.",
            ),
        )
        return redirect(localize_path(reverse("stories:detail", args=[slug]), lang) + "#story-reactions")
    return redirect(localize_path(story.get_absolute_url(), lang) + "#story-reactions")


@login_required
@never_cache
def story_comment_delete(request, pk):
    lang = current_lang(request)
    comment = get_object_or_404(StoryComment.objects.select_related("story"), pk=pk, author=request.user)
    story_url = localize_path(comment.story.get_absolute_url(), lang)
    if request.method == "POST":
        comment.delete()
        messages.success(
            request,
            _say(request, "Comment deleted.", "கருத்து நீக்கப்பட்டது."),
        )
        return redirect(story_url + "#story-comments")
    return render(
        request,
        "requests/confirm_delete.html",
        {
            "heading_en": "Delete this comment?",
            "heading_ta": "இந்தக் கருத்தை நீக்கவா?",
            "label": comment.public_body[:160],
            "action": reverse("stories:comment-delete", args=[comment.pk]),
            "cancel": story_url + "#story-comments",
        },
    )


def _handle_story_report(request, *, story, story_comment=None):
    lang = current_lang(request)
    cancel_url = localize_path(story.get_absolute_url(), lang)
    if story_comment is not None:
        cancel_url = f"{cancel_url}#story-comment-{story_comment.pk}"
    form = ReportForm(request.POST or None)
    if request.method == "POST":
        if not allow_rate(request, "report"):
            form.add_error(
                None,
                _say(
                    request,
                    "Too many reports right now. Wait a few minutes and try again.",
                    "அதிக புகார்கள் அனுப்பப்பட்டுவிட்டன. சிறிது நேரம் கழித்து மீண்டும் முயலவும்.",
                ),
            )
        elif form.is_valid():
            try:
                with transaction.atomic():
                    ContentReport.objects.create(
                        reporter=request.user,
                        layoff_story=story,
                        story_comment=story_comment,
                        reason=form.cleaned_data["reason"],
                        detail=form.cleaned_data.get("detail", ""),
                    )
            except IntegrityError:
                messages.info(
                    request,
                    _say(
                        request,
                        "You already reported this. Our team will review it.",
                        "நீங்கள் இதை ஏற்கெனவே புகாரளித்துவிட்டீர்கள். எங்கள் குழு பரிசீலிக்கும்.",
                    ),
                )
                return redirect(cancel_url)
            except DatabaseError:
                trip_db_circuit()
                logger.warning("story_report: database unavailable")
                form.add_error(
                    None,
                    _say(
                        request,
                        "Could not submit your report right now. Please try again shortly.",
                        "இப்போது புகாரை அனுப்ப முடியவில்லை. சிறிது நேரத்தில் மீண்டும் முயலவும்.",
                    ),
                )
            else:
                messages.success(
                    request,
                    _say(
                        request,
                        "Thanks. Staff will review this report privately.",
                        "நன்றி. பணியாளர்கள் இந்தப் புகாரைத் தனிப்பட்ட முறையில் பரிசீலிப்பார்கள்.",
                    ),
                )
                return redirect(cancel_url)
    return render(
        request,
        "requests/report.html",
        {
            "story": story,
            "story_comment": story_comment,
            "form": form,
            "cancel": cancel_url,
        },
    )


@login_required
@never_cache
def story_report(request, slug):
    story = get_object_or_404(LayoffStory, slug=slug)
    return _handle_story_report(request, story=story)


@login_required
@never_cache
def story_comment_report(request, pk):
    comment = get_object_or_404(StoryComment.objects.select_related("story"), pk=pk)
    return _handle_story_report(request, story=comment.story, story_comment=comment)
