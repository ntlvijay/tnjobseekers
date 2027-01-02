import json
import logging
from datetime import timedelta
from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView, PasswordResetConfirmView, PasswordResetView
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import DatabaseError, IntegrityError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseNotModified, JsonResponse
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.cache import patch_vary_headers
from django.utils.http import http_date
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_GET, require_POST

from listings.choices import Category, District
from moderation.models import ContentReport
from moderation.ratelimit import allow_rate
from pages.cache_utils import cached_first_page, db_circuit_open, jr_cache_ver, trip_db_circuit
from pages.language import current_lang, safe_next
from pages.seo import (
    breadcrumb_ld,
    choice_label,
    collection_ld,
    discussion_ld,
    dumps_ld,
    graph_ld,
    title_with_place,
)
from pages.share import post_share_payload
from seekers.forms import CommentForm, JobRequestForm, LoginForm, RegisterForm, ReportForm
from seekers.models import (
    REACTION_EMOJIS,
    Comment,
    CommentReaction,
    DirectThread,
    JobRequest,
    ThreadTyping,
    users_blocked_between,
)
from seekers.signals import invalidate_job_request_caches
from seekers.thread import etag_matches, serialize_comment, serialize_thread, thread_etag, thread_version

POSTED_WINDOWS = {
    "day": timedelta(days=1),
    "week": timedelta(days=7),
    "month": timedelta(days=30),
    "year": timedelta(days=365),
}
POSTED_CHOICES = (
    ("day", "Past day / கடந்த 1 நாள்"),
    ("week", "Past week / கடந்த 1 வாரம்"),
    ("month", "Past month / கடந்த 1 மாதம்"),
    ("year", "Past year / கடந்த 1 ஆண்டு"),
)
SEARCH_MAX = 80
SEARCH_TOKEN_CAP = 8
MAX_JSON_BODY_BYTES = 4096
_AUTHOR_DEFER = ("author__password", "author__email", "author__last_login", "author__date_joined")

logger = logging.getLogger(__name__)


def _say(request, en, ta):
    return ta if current_lang(request) == "ta" else en


class SeekerLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def post(self, request, *args, **kwargs):
        if not allow_rate(request, "login"):
            form = self.get_form()
            form.add_error(None, _rate_message(request))
            return self.render_to_response(self.get_context_data(form=form))
        return super().post(request, *args, **kwargs)


class SeekerLogoutView(LogoutView):
    next_page = reverse_lazy("home")


def _mark_invalid_fields(form):
    for name in form.errors:
        if name in form.fields:
            form.fields[name].widget.attrs["aria-invalid"] = "true"
    return form


class SeekerPasswordResetView(PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.txt"
    subject_template_name = "accounts/password_reset_subject.txt"
    success_url = reverse_lazy("password_reset_done")

    def post(self, request, *args, **kwargs):
        if not allow_rate(request, "reset"):
            form = self.get_form()
            form.add_error(None, _rate_message(request))
            return self.render_to_response(self.get_context_data(form=form))
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        _mark_invalid_fields(form)
        return super().form_invalid(form)


class SeekerPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("password_reset_complete")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs.setdefault("class", "control")
        return form

    def form_invalid(self, form):
        _mark_invalid_fields(form)
        return super().form_invalid(form)


class SeekerPasswordChangeView(PasswordChangeView):
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("password_change_done")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs.setdefault("class", "control")
        return form

    def form_invalid(self, form):
        _mark_invalid_fields(form)
        return super().form_invalid(form)


@sensitive_post_parameters("password1", "password2")
@never_cache
def register(request):
    if request.user.is_authenticated:
        return redirect("seekers:list")
    form = RegisterForm(request.POST or None)
    if request.method == "POST":
        if not allow_rate(request, "register"):
            form.add_error(None, _rate_message(request))
        elif form.is_valid():
            try:
                user = form.save()
            except IntegrityError:
                form.add_error(
                    "email",
                    _say(
                        request,
                        "Could not create this account. Try logging in or use another email.",
                        "கணக்கை உருவாக்க முடியவில்லை. உள்நுழையவும் அல்லது வேறு மின்னஞ்சல் பயன்படுத்தவும்.",
                    ),
                )
            except DatabaseError:
                logger.warning("register: database unavailable during account creation")
                form.add_error(
                    None,
                    _say(
                        request,
                        "Registration is temporarily unavailable. Please try again shortly.",
                        "கணக்கு உருவாக்கம் தற்காலிகமாக கிடைக்கவில்லை. சிறிது நேரத்தில் மீண்டும் முயலவும்.",
                    ),
                )
            else:
                login(request, user)
                messages.success(
                    request,
                    _say(
                        request,
                        "Account created. You can post the job you want.",
                        "கணக்கு வெற்றிகரமாக உருவாக்கப்பட்டது. உங்கள் வேலைத் தேவையைப் பதிவிடலாம்.",
                    ),
                )
                nxt = safe_next(request.GET.get("next") or request.POST.get("next"), request)
                if nxt != "/" and not nxt.startswith(("/accounts/", "/admin/")):
                    return redirect(nxt)
                return redirect("seekers:create")
    return render(request, "accounts/register.html", {"form": form})


def parse_search_query(raw):
    text = " ".join((raw or "").split())[:SEARCH_MAX]
    tokens = [part for part in text.split() if part][:SEARCH_TOKEN_CAP]
    return text, tokens


def apply_keyword_search(posts, tokens):
    for token in tokens:
        posts = posts.filter(Q(title__icontains=token) | Q(description__icontains=token))
    return posts


def request_list(request):
    district_values = {value for value, _label in District.choices}
    category_values = {value for value, _label in Category.choices}
    situation_values = {value for value, _label in JobRequest.Situation.choices}
    district = request.GET.get("district", "")
    category = request.GET.get("category", "")
    situation = request.GET.get("situation", "")
    posted = request.GET.get("posted", "")
    search_q, tokens = parse_search_query(request.GET.get("q", ""))
    if district not in district_values:
        district = ""
    if category not in category_values:
        category = ""
    if situation not in situation_values and situation != "ready":
        situation = ""
    if posted not in POSTED_WINDOWS:
        posted = ""
    is_default_page1 = (
        not district
        and not category
        and not situation
        and not posted
        and not tokens
        and (request.GET.get("page") or "1") in {"", "1"}
    )
    if is_default_page1:
        page_obj = cached_first_page(
            f"vp:requests:p1:{jr_cache_ver()}",
            lambda: (
                JobRequest.objects.select_related("author")
                .defer(*_AUTHOR_DEFER)
                .annotate(comment_count=Count("comments"))
                .order_by("-created_at", "-pk")
            ),
            per_page=10,
            label="request_list default page 1",
        )
    elif db_circuit_open():
        page_obj = Paginator([], 10).get_page(1)
    else:
        try:
            posts = (
                JobRequest.objects.select_related("author")
                .defer(*_AUTHOR_DEFER)
                .annotate(comment_count=Count("comments"))
            )
            if district:
                posts = posts.filter(district=district)
            if category:
                posts = posts.filter(category=category)
            if situation == "ready":
                posts = posts.filter(
                    situation__in=(JobRequest.Situation.LAYOFF, JobRequest.Situation.IMMEDIATE)
                )
            elif situation:
                posts = posts.filter(situation=situation)
            if posted:
                posts = posts.filter(created_at__gte=timezone.now() - POSTED_WINDOWS[posted])
            posts = apply_keyword_search(posts, tokens)
            posts = posts.order_by("-created_at", "-pk")
            page_obj = Paginator(posts, 10).get_page(request.GET.get("page"))
            page_obj.object_list = list(page_obj.object_list)
        except DatabaseError:
            trip_db_circuit()
            logger.warning("request_list: database unavailable")
            page_obj = Paginator([], 10).get_page(1)
    params = request.GET.copy()
    params.pop("page", None)
    if search_q:
        params["q"] = search_q
    else:
        params.pop("q", None)
    lang = current_lang(request)
    if lang == "ta" and not params.get("lang"):
        params["lang"] = "ta"
    facet_place = choice_label(District(district).label, lang) if district else ""
    facet_work = choice_label(Category(category).label, lang) if category else ""
    if situation == "ready":
        facet_situation = "உடனே சேரத் தயார் / பணிநீக்கம்" if lang == "ta" else "Can join immediately / layoff"
    else:
        facet_situation = choice_label(JobRequest.Situation(situation).label, lang) if situation else ""
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {"name": "வேலைத் தேவைகள்" if lang == "ta" else "Job requests", "url": request.build_absolute_uri("/requests/")},
    ]
    if facet_place:
        crumbs.append({"name": facet_place, "url": request.build_absolute_uri(request.get_full_path())})
    elif facet_work:
        crumbs.append({"name": facet_work, "url": request.build_absolute_uri(request.get_full_path())})
    elif facet_situation:
        crumbs.append({"name": facet_situation, "url": request.build_absolute_uri(request.get_full_path())})
    list_ld = dumps_ld(
        graph_ld(
            collection_ld(
                request,
                "தமிழ்நாடு வேலைத் தேவைகள்" if lang == "ta" else "Job Requests in Tamil Nadu",
            ),
            breadcrumb_ld(request, crumbs),
        )
    )
    return render(
        request,
        "requests/list.html",
        {
            "page_obj": page_obj,
            "page_ld": list_ld,
            "districts": District.choices,
            "categories": Category.choices,
            "situations": JobRequest.Situation.choices,
            "posted_choices": POSTED_CHOICES,
            "selected_district": district,
            "selected_category": category,
            "selected_situation": situation,
            "selected_posted": posted,
            "search_q": search_q,
            "query_no_page": params.urlencode(),
            "facet_place": facet_place,
            "facet_work": facet_work,
            "facet_situation": facet_situation,
            "crumbs": crumbs,
        },
    )


def _rate_message(request):
    return _say(
        request,
        "Too many attempts. Wait a minute and try again.",
        "பல முறை முயன்றீர்கள். ஒரு நிமிடம் கழித்து மீண்டும் முயல்க.",
    )


def _rate_json(request):
    response = _json({"ok": False, "error": "rate"}, status=429)
    response["Retry-After"] = "60"
    return response


def _wants_json(request):
    return "application/json" in request.headers.get("Accept", "")


def _json(payload, status=200):
    response = JsonResponse(payload, status=status)
    response["X-Robots-Tag"] = "noindex, follow"
    return response


def _comment_form(request, data=None):
    form = CommentForm(data)
    form.fields["body"].widget.attrs["placeholder"] = _say(
        request,
        "Write a public reply…",
        "பொதுப் பதிலை எழுதுங்கள்…",
    )
    return form


def _resolve_parent(post, parent_id):
    if not parent_id:
        return None
    parent = Comment.objects.filter(pk=parent_id, job_request=post).first()
    if parent and parent.parent_id:
        return parent.parent
    return parent


def _read_json_body(request):
    raw_body = request.body
    if len(raw_body) > MAX_JSON_BODY_BYTES:
        return None
    try:
        payload = json.loads(raw_body.decode() or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    return payload


def _find_serialized_comment(thread_payload, comment_id):
    for node in thread_payload.get("comments") or ():
        if node.get("id") == comment_id:
            return node
        for reply in node.get("replies") or ():
            if reply.get("id") == comment_id:
                return reply
    return None


def request_detail(request, slug):
    post = get_object_or_404(
        JobRequest.objects.select_related("author", "author__profile").defer(*_AUTHOR_DEFER),
        slug=slug,
    )
    form = _comment_form(request)
    if request.method == "POST":
        if not request.user.is_authenticated:
            if _wants_json(request):
                return _json({"ok": False, "error": "auth"}, status=401)
            return redirect(f"{reverse('login')}?next={quote(post.get_absolute_url(), safe='/')}")
        form = _comment_form(request, request.POST)
        if form.is_valid():
            if not allow_rate(request, "comment"):
                if _wants_json(request):
                    return _rate_json(request)
                form.add_error(None, _rate_message(request))
            else:
                comment = form.save(commit=False)
                comment.job_request = post
                comment.author = request.user
                comment.parent = _resolve_parent(post, form.cleaned_data.get("parent"))
                try:
                    comment.save()
                    ThreadTyping.objects.filter(job_request=post, user=request.user).delete()
                except DatabaseError:
                    logger.warning("request_detail: failed to save comment on post %s", post.pk)
                    if _wants_json(request):
                        response = _json({"ok": False, "error": "unavailable"}, status=503)
                        response["Retry-After"] = "30"
                        return response
                    form.add_error(
                        None,
                        _say(
                            request,
                            "Could not post your comment right now. Please try again shortly.",
                            "இப்போது உங்கள் பதிலைப் பதிவிட முடியவில்லை. சிறிது நேரத்தில் மீண்டும் முயலவும்.",
                        ),
                    )
                else:
                    if _wants_json(request):
                        thread_payload = serialize_thread(request, post)
                        comment_payload = _find_serialized_comment(thread_payload, comment.pk) or serialize_comment(
                            comment,
                            request.user,
                            current_lang(request),
                            include_replies=not comment.parent_id,
                        )
                        return _json({"ok": True, "comment": comment_payload, "thread": thread_payload})
                    messages.success(request, _say(request, "Comment posted.", "உங்கள் பதில் வெற்றிகரமாகப் பதிவானது."))
                    return redirect(post.get_absolute_url())
        if _wants_json(request):
            return _json({"ok": False, "errors": form.errors.get_json_data()}, status=400)
    thread_data = serialize_thread(request, post)
    comment_count = sum(1 + len(node.get("replies") or ()) for node in thread_data["comments"])
    related = list(
        JobRequest.objects.select_related("author")
        .defer(*_AUTHOR_DEFER)
        .annotate(comment_count=Count("comments"))
        .filter(district=post.district)
        .exclude(pk=post.pk)
        .order_by("-created_at")[:4]
    )
    if len(related) < 3:
        extra = (
            JobRequest.objects.select_related("author")
            .defer(*_AUTHOR_DEFER)
            .annotate(comment_count=Count("comments"))
            .filter(category=post.category)
            .exclude(pk=post.pk)
            .exclude(pk__in=[row.pk for row in related])
            .order_by("-created_at")[: 4 - len(related)]
        )
        related.extend(extra)
    lang = current_lang(request)
    district_label = choice_label(post.get_district_display(), lang)
    page_title = title_with_place(
        post.public_title,
        district_label,
        choice_label(post.get_district_display(), "en"),
        choice_label(post.get_district_display(), "ta"),
    )
    list_url = request.build_absolute_uri("/requests/")
    crumbs = [
        {"name": "முகப்பு" if lang == "ta" else "Home", "url": request.build_absolute_uri("/")},
        {"name": "வேலைத் தேவைகள்" if lang == "ta" else "Job requests", "url": list_url},
        {"name": post.public_title, "url": request.build_absolute_uri(post.get_absolute_url())},
    ]
    page_ld = dumps_ld(graph_ld(discussion_ld(request, post, comment_count), breadcrumb_ld(request, crumbs)))
    author_profile = getattr(post.author, "profile", None)
    is_post_author = request.user.is_authenticated and request.user.pk == post.author_id
    author_accepts_dm = author_profile.accepts_dm_requests if author_profile is not None else True
    dm_blocked = (
        users_blocked_between(request.user.pk, post.author_id)
        if request.user.is_authenticated and not is_post_author
        else False
    )
    existing_dm_thread = None
    if request.user.is_authenticated and not is_post_author and not dm_blocked:
        existing_dm_thread = (
            DirectThread.objects.filter(
                Q(requester_id=request.user.pk, recipient_id=post.author_id, job_request=post)
                | Q(requester_id=post.author_id, recipient_id=request.user.pk, job_request=post)
                | (
                    (
                        Q(requester_id=request.user.pk, recipient_id=post.author_id)
                        | Q(requester_id=post.author_id, recipient_id=request.user.pk)
                    )
                    & Q(status=DirectThread.Status.ACCEPTED)
                )
            )
            .filter(status__in=(DirectThread.Status.PENDING, DirectThread.Status.ACCEPTED))
            .order_by("-last_message_at")
            .first()
        )
    can_dm_author = bool(author_accepts_dm and not is_post_author and not dm_blocked and not post.is_hired)
    response = render(
        request,
        "requests/detail.html",
        {
            "post": post,
            "author_profile": author_profile if (author_profile and (author_profile.is_public or is_post_author)) else None,
            "can_dm_author": can_dm_author,
            "existing_dm_thread": existing_dm_thread,
            "form": form,
            "thread": thread_data,
            "page_ld": page_ld,
            "related_posts": related,
            "crumbs": crumbs,
            "page_title": page_title,
            "district_label": district_label,
            "category_label": choice_label(post.get_category_display(), lang),
            "meta_summary": " ".join(post.public_description.split())[:150],
            "post_share": post_share_payload(request, post, lang),
        },
    )
    response["Last-Modified"] = http_date(post.updated_at.timestamp())
    response["Cache-Control"] = "private, no-cache"
    patch_vary_headers(response, ("Cookie",))
    return response


def _thread_headers(response, etag):
    response["ETag"] = etag
    response["Cache-Control"] = "private, no-cache"
    return response


@require_GET
def thread_snapshot(request, slug):
    if not allow_rate(request, "poll"):
        return _rate_json(request)
    try:
        post = get_object_or_404(JobRequest.objects.only("pk", "slug"), slug=slug)
        version = thread_version(post)
        etag = thread_etag(request, post, version)
        if etag_matches(request, etag):
            return _thread_headers(HttpResponseNotModified(), etag)
        return _thread_headers(_json(serialize_thread(request, post)), etag)
    except DatabaseError:
        logger.warning("thread_snapshot: database unavailable for %s", slug)
        response = _json({"ok": False, "error": "unavailable"}, status=503)
        response["Retry-After"] = "30"
        return response


@require_POST
def thread_typing(request, slug):
    if not request.user.is_authenticated:
        return _json({"ok": False, "error": "auth"}, status=401)
    if not allow_rate(request, "typing"):
        return _rate_json(request)
    if "application/json" in (request.content_type or ""):
        payload = _read_json_body(request)
        if payload is None:
            return _json({"ok": False, "error": "json"}, status=400)
    else:
        payload = request.POST
    flag = payload.get("typing", True)
    active = str(flag).lower() not in {"0", "false", "off", ""}
    try:
        post = get_object_or_404(JobRequest.objects.only("pk", "slug"), slug=slug)
        if active:
            ThreadTyping.objects.update_or_create(job_request=post, user=request.user)
        else:
            ThreadTyping.objects.filter(job_request=post, user=request.user).delete()
    except DatabaseError:
        logger.warning("thread_typing: database unavailable for %s", slug)
        response = _json({"ok": False, "error": "unavailable"}, status=503)
        response["Retry-After"] = "30"
        return response
    return _json({"ok": True})


@require_POST
def comment_react(request, pk):
    if not request.user.is_authenticated:
        return _json({"ok": False, "error": "auth"}, status=401)
    if not allow_rate(request, "react"):
        return _rate_json(request)
    if "application/json" in (request.content_type or ""):
        payload = _read_json_body(request)
        if payload is None:
            return _json({"ok": False, "error": "json"}, status=400)
    else:
        payload = request.POST
    raw_emoji = payload.get("emoji")
    if not isinstance(raw_emoji, str):
        return _json({"ok": False, "error": "emoji"}, status=400)
    emoji = raw_emoji.strip()
    if emoji in {"❤", "♥️"}:
        emoji = "❤️"
    if emoji not in REACTION_EMOJIS:
        return _json({"ok": False, "error": "emoji"}, status=400)
    try:
        comment = get_object_or_404(Comment.objects.select_related("author").defer(*_AUTHOR_DEFER), pk=pk)
        deleted, _unused = CommentReaction.objects.filter(comment=comment, user=request.user, emoji=emoji).delete()
        if not deleted:
            try:
                CommentReaction.objects.create(comment=comment, user=request.user, emoji=emoji)
            except IntegrityError:
                pass
        packed = serialize_comment(comment, request.user, current_lang(request), include_replies=False)
    except DatabaseError:
        logger.warning("comment_react: database unavailable for comment %s", pk)
        response = _json({"ok": False, "error": "unavailable"}, status=503)
        response["Retry-After"] = "30"
        return response
    return _json({"ok": True, "id": comment.pk, "reactions": packed["reactions"]})


@login_required
@never_cache
def request_create(request):
    initial = {}
    preset = request.GET.get("situation", "")
    if preset in {value for value, _label in JobRequest.Situation.choices}:
        initial["situation"] = preset
    preset_district = request.GET.get("district", "")
    if preset_district in {value for value, _label in District.choices}:
        initial["district"] = preset_district
    form = JobRequestForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        if not allow_rate(request, "post"):
            form.add_error(None, _rate_message(request))
        else:
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, _say(request, "Your request is public.", "உங்கள் வேலைத் தேவை வெற்றிகரமாகப் பொதுவில் பதிவிடப்பட்டது."))
            return redirect(post.get_absolute_url())
    return render(request, "requests/form.html", {"form": form, "editing": False})


@login_required
@require_POST
def request_toggle_hired(request, slug):
    post = get_object_or_404(JobRequest, slug=slug, author=request.user)
    new_state = not post.is_hired
    JobRequest.objects.filter(pk=post.pk).update(is_hired=new_state, updated_at=timezone.now())
    invalidate_job_request_caches(post.pk)
    messages.success(
        request,
        _say(
            request,
            "Marked as hired! New message requests on this post are paused."
            if new_state
            else "Job request reopened for replies and message requests.",
            "'வேலை கிடைத்தது' எனக் குறிக்கப்பட்டது! புதிய செய்திக் கோரிக்கைகள் நிறுத்தப்பட்டன."
            if new_state
            else "வேலைத் தேவை மீண்டும் திறக்கப்பட்டது.",
        ),
    )
    nxt = safe_next(request.POST.get("next") or request.GET.get("next"), request)
    if nxt != "/" and not nxt.startswith("/admin/"):
        return redirect(nxt)
    return redirect(post.get_absolute_url())


@login_required
@never_cache
def request_edit(request, slug):
    post = get_object_or_404(JobRequest, slug=slug, author=request.user)
    form = JobRequestForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _say(request, "Request updated.", "கோரிக்கை வெற்றிகரமாகப் புதுப்பிக்கப்பட்டது."))
        return redirect(post.get_absolute_url())
    return render(request, "requests/form.html", {"form": form, "editing": True, "post": post})


@login_required
@never_cache
def request_delete(request, slug):
    post = get_object_or_404(JobRequest, slug=slug, author=request.user)
    if request.method == "POST":
        post.delete()
        messages.success(request, _say(request, "Request removed.", "கோரிக்கை நீக்கப்பட்டது."))
        return redirect("seekers:list")
    return render(
        request,
        "requests/confirm_delete.html",
        {
            "heading_en": "Delete this request?",
            "heading_ta": "இந்தக் கோரிக்கையை நீக்க விரும்புகிறீர்களா?",
            "label": post.public_title,
            "action": request.path,
            "cancel": post.get_absolute_url(),
        },
    )


@never_cache
def comment_delete(request, pk):
    if not request.user.is_authenticated:
        if _wants_json(request):
            return _json({"ok": False, "error": "auth"}, status=401)
        return redirect(f"{reverse('login')}?next={quote(request.path, safe='/')}")
    comment = get_object_or_404(Comment.objects.select_related("job_request"), pk=pk, author=request.user)
    back = comment.job_request.get_absolute_url()
    if request.method == "POST":
        comment_id = comment.pk
        comment.delete()
        if _wants_json(request):
            return _json({"ok": True, "id": comment_id})
        messages.success(request, _say(request, "Comment removed.", "பதில் நீக்கப்பட்டது."))
        return redirect(back)
    return render(
        request,
        "requests/confirm_delete.html",
        {
            "heading_en": "Delete this comment?",
            "heading_ta": "இந்தப் பதிலை நீக்க விரும்புகிறீர்களா?",
            "label": comment.public_body[:160],
            "action": request.path,
            "cancel": back,
        },
    )


def _reason_choices(request):
    labels = {
        ContentReport.Reason.SPAM: ("Spam", "ஸ்பேம்"),
        ContentReport.Reason.SCAM: ("Scam or fee", "ஏமாற்று / கட்டணம்"),
        ContentReport.Reason.ABUSE: ("Abuse", "முறைகேடு"),
        ContentReport.Reason.PERSONAL: ("Personal details", "தனிப்பட்ட விவரங்கள்"),
        ContentReport.Reason.OTHER: ("Other", "மற்றவை"),
    }
    tamil = current_lang(request) == "ta"
    return [(value, labels[value][1 if tamil else 0]) for value, _ in ContentReport.Reason.choices]


def _save_report(request, job_request, comment):
    form = ReportForm(request.POST or None)
    form.fields["reason"].choices = _reason_choices(request)
    own = comment.author_id == request.user.id if comment else job_request.author_id == request.user.id
    back = job_request.get_absolute_url()
    if own:
        messages.error(
            request,
            _say(request, "You cannot report your own post.", "உங்கள் சொந்தப் பதிவைப் புகாரளிக்க முடியாது."),
        )
        return redirect(back)
    if request.method == "POST" and not allow_rate(request, "report"):
        messages.error(request, _rate_message(request))
        return redirect(back)
    existing = ContentReport.objects.filter(reporter=request.user)
    if comment:
        existing = existing.filter(comment=comment)
    else:
        existing = existing.filter(job_request=job_request, comment__isnull=True)
    if existing.exists():
        messages.info(
            request,
            _say(request, "You already reported this.", "இதை ஏற்கனவே புகாரளித்துள்ளீர்கள்."),
        )
        return redirect(back)
    if request.method == "POST" and form.is_valid():
        try:
            ContentReport.objects.create(
                reporter=request.user,
                job_request=job_request,
                comment=comment,
                reason=form.cleaned_data["reason"],
                detail=(form.cleaned_data.get("detail") or "").strip(),
            )
        except IntegrityError:
            messages.info(
                request,
                _say(request, "You already reported this.", "இதை ஏற்கனவே புகாரளித்துள்ளீர்கள்."),
            )
            return redirect(back)
        messages.success(
            request,
            _say(request, "Staff will review this report.", "பணியாளர்கள் இந்தப் புகாரைப் பார்ப்பார்கள்."),
        )
        return redirect(back)
    return render(
        request,
        "requests/report.html",
        {
            "form": form,
            "post": job_request,
            "comment": comment,
            "cancel": back,
        },
    )


@login_required
@never_cache
def request_report(request, slug):
    post = get_object_or_404(JobRequest, slug=slug)
    return _save_report(request, post, None)


@login_required
@never_cache
def comment_report(request, pk):
    comment = get_object_or_404(Comment.objects.select_related("job_request"), pk=pk)
    return _save_report(request, comment.job_request, comment)
