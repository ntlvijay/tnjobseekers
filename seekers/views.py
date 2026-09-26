import json
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView, PasswordResetConfirmView, PasswordResetView
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone

from listings.choices import Category, District
from pages.language import current_lang
from seekers.forms import CommentForm, JobRequestForm, LoginForm, RegisterForm
from seekers.models import Comment, JobRequest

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


def _say(request, en, ta):
    return ta if current_lang(request) == "ta" else en


class SeekerLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class SeekerLogoutView(LogoutView):
    next_page = reverse_lazy("home")


class SeekerPasswordResetView(PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.txt"
    subject_template_name = "accounts/password_reset_subject.txt"
    success_url = reverse_lazy("password_reset_done")


class SeekerPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("password_reset_complete")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs.setdefault("class", "control")
        return form


class SeekerPasswordChangeView(PasswordChangeView):
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("password_change_done")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs.setdefault("class", "control")
        return form


def register(request):
    if request.user.is_authenticated:
        return redirect("seekers:list")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(
            request,
            _say(
                request,
                "Account created. You can post the job you want.",
                "கணக்கு வெற்றிகரமாக உருவாக்கப்பட்டது. உங்கள் வேலைத் தேவையைப் பதிவிடலாம்.",
            ),
        )
        nxt = request.GET.get("next") or request.POST.get("next")
        if nxt and nxt.startswith("/") and not nxt.startswith("//"):
            return redirect(nxt)
        return redirect("seekers:create")
    return render(request, "accounts/register.html", {"form": form})


def request_list(request):
    district_values = {value for value, _label in District.choices}
    category_values = {value for value, _label in Category.choices}
    district = request.GET.get("district", "")
    category = request.GET.get("category", "")
    posted = request.GET.get("posted", "")
    if district not in district_values:
        district = ""
    if category not in category_values:
        category = ""
    if posted not in POSTED_WINDOWS:
        posted = ""
    posts = JobRequest.objects.select_related("author").annotate(comment_count=Count("comments"))
    if district:
        posts = posts.filter(district=district)
    if category:
        posts = posts.filter(category=category)
    if posted:
        posts = posts.filter(created_at__gte=timezone.now() - POSTED_WINDOWS[posted])
    posts = posts.order_by("-created_at")
    page_obj = Paginator(posts, 10).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(
        request,
        "requests/list.html",
        {
            "page_obj": page_obj,
            "districts": District.choices,
            "categories": Category.choices,
            "posted_choices": POSTED_CHOICES,
            "selected_district": district,
            "selected_category": category,
            "selected_posted": posted,
            "query_no_page": params.urlencode(),
        },
    )


def request_detail(request, slug):
    post = get_object_or_404(JobRequest.objects.select_related("author"), slug=slug)
    form = CommentForm()
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"/accounts/login/?next={post.get_absolute_url()}")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.job_request = post
            comment.author = request.user
            comment.save()
            messages.success(request, _say(request, "Comment posted.", "உங்கள் பதில் வெற்றிகரமாகப் பதிவானது."))
            return redirect(post.get_absolute_url())
    summary = " ".join(post.description.split())[:300]
    page_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": post.title,
            "description": summary,
            "url": request.build_absolute_uri(post.get_absolute_url()),
        },
        ensure_ascii=False,
    ).replace("<", "\\u003c")
    return render(
        request,
        "requests/detail.html",
        {
            "post": post,
            "form": form,
            "comments": post.comments.select_related("author"),
            "page_ld": page_ld,
        },
    )


@login_required
def request_create(request):
    form = JobRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, _say(request, "Your request is public.", "உங்கள் வேலைத் தேவை வெற்றிகரமாகப் பொதுவில் பதிவிடப்பட்டது."))
        return redirect(post.get_absolute_url())
    return render(request, "requests/form.html", {"form": form, "editing": False})


@login_required
def request_edit(request, slug):
    post = get_object_or_404(JobRequest, slug=slug, author=request.user)
    form = JobRequestForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _say(request, "Request updated.", "கோரிக்கை வெற்றிகரமாகப் புதுப்பிக்கப்பட்டது."))
        return redirect(post.get_absolute_url())
    return render(request, "requests/form.html", {"form": form, "editing": True, "post": post})


@login_required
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
            "label": post.title,
            "action": request.path,
            "cancel": post.get_absolute_url(),
        },
    )


@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    back = comment.job_request.get_absolute_url()
    if request.method == "POST":
        comment.delete()
        messages.success(request, _say(request, "Comment removed.", "பதில் நீக்கப்பட்டது."))
        return redirect(back)
    return render(
        request,
        "requests/confirm_delete.html",
        {
            "heading_en": "Delete this comment?",
            "heading_ta": "இந்தப் பதிலை நீக்க விரும்புகிறீர்களா?",
            "label": comment.body,
            "action": request.path,
            "cancel": back,
        },
    )
