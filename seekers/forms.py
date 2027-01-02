from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q

from moderation.models import ContentReport
from pages.language import phrase
from seekers.models import (
    Comment,
    JobRequest,
    LayoffStory,
    MemberProfile,
    StoryComment,
    _blocked_hits,
)


class AriaInvalidMixin:
    """Mark invalid bound form fields with aria-invalid="true" for assistive tech and CSS."""

    def _mark_invalid_widgets(self):
        for name, field in self.fields.items():
            if name in self._errors:
                field.widget.attrs["aria-invalid"] = "true"

    def full_clean(self):
        super().full_clean()
        if self.is_bound:
            self._mark_invalid_widgets()

    def add_error(self, field, error):
        super().add_error(field, error)
        if field and field in self.fields:
            self.fields[field].widget.attrs["aria-invalid"] = "true"


class RegisterForm(AriaInvalidMixin, UserCreationForm):
    name = forms.CharField(max_length=80, label="Name")
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ("email", "name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "control")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).exists():
            raise forms.ValidationError(
                phrase(
                    "Could not create this account. Try logging in or use another email.",
                    "கணக்கை உருவாக்க முடியவில்லை. உள்நுழையவும் அல்லது வேறு மின்னஞ்சல் பயன்படுத்தவும்.",
                )
            )
        if len(email) > 150:
            raise forms.ValidationError(
                phrase(
                    "Use an email address of 150 characters or fewer.",
                    "மின்னஞ்சல் முகவரி 150 எழுத்துகளுக்குள் இருக்க வேண்டும்.",
                )
            )
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"]
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["name"].strip()
        if commit:
            user.save()
        return user


class LoginForm(AriaInvalidMixin, AuthenticationForm):
    username = forms.EmailField(label="Email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "control")

    def clean_username(self):
        return self.cleaned_data["username"].strip().lower()


class JobRequestForm(AriaInvalidMixin, forms.ModelForm):
    situation = forms.ChoiceField(
        choices=JobRequest.Situation.choices,
        required=False,
        initial=JobRequest.Situation.OPEN,
        label="Availability / Situation",
        widget=forms.Select(attrs={"class": "control"}),
    )

    class Meta:
        model = JobRequest
        fields = ("title", "district", "category", "situation", "description")
        labels = {
            "title": "What work do you want?",
            "district": "District",
            "category": "Department",
            "situation": "Availability / Situation",
            "description": "Description",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "control"}),
            "district": forms.Select(attrs={"class": "control"}),
            "category": forms.Select(attrs={"class": "control"}),
            "description": forms.Textarea(attrs={"class": "control", "rows": 6, "maxlength": 5000}),
        }

    def clean_title(self):
        title = " ".join((self.cleaned_data.get("title") or "").split())
        if len(title) < 8 or len(title.split()) < 2:
            raise forms.ValidationError(
                phrase(
                    "Use a clear title with your role and city (at least 2 words, e.g. Part-time Photographer in Madurai).",
                    "உங்கள் பணி மற்றும் ஊரைக் குறிப்பிடும் தெளிவான தலைப்பை எழுதுங்கள் (குறைந்தது 2 சொற்கள், எ.கா. பகுதிநேர புகைப்படக்கலைஞர் — மதுரை).",
                )
            )
        return title

    def clean_situation(self):
        return self.cleaned_data.get("situation") or JobRequest.Situation.OPEN


class CommentForm(AriaInvalidMixin, forms.ModelForm):
    parent = forms.IntegerField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = Comment
        fields = ("body",)
        labels = {"body": "Comment"}
        widgets = {
            "body": forms.Textarea(
                attrs={
                    "class": "control thread-input",
                    "rows": 1,
                    "maxlength": 2000,
                    "autocomplete": "off",
                    "required": True,
                }
            )
        }

    def clean_body(self):
        body = (self.cleaned_data.get("body") or "").strip()
        if not body:
            raise forms.ValidationError(phrase("Write a reply first.", "முதலில் ஒரு பதிலை எழுதுங்கள்."))
        return body

    def clean_parent(self):
        return self.cleaned_data.get("parent") or None


class ReportForm(AriaInvalidMixin, forms.Form):
    reason = forms.ChoiceField(choices=ContentReport.Reason.choices)
    detail = forms.CharField(required=False, max_length=400, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "control")


class LayoffStoryForm(AriaInvalidMixin, forms.ModelForm):
    class Meta:
        model = LayoffStory
        fields = ("title", "sector", "district", "stage", "company_or_sector", "body", "is_anonymous")
        widgets = {
            "title": forms.TextInput(attrs={"class": "control", "maxlength": 160}),
            "sector": forms.Select(attrs={"class": "control"}),
            "district": forms.Select(attrs={"class": "control"}),
            "stage": forms.Select(attrs={"class": "control"}),
            "company_or_sector": forms.TextInput(attrs={"class": "control", "maxlength": 80}),
            "body": forms.Textarea(attrs={"class": "control", "rows": 8, "maxlength": 6000}),
        }

    def clean_title(self):
        val = (self.cleaned_data.get("title") or "").strip()
        if len(val) < 10:
            raise forms.ValidationError(
                phrase("Write a clear headline (at least 10 characters).", "தெளிவான தலைப்பை எழுதுங்கள் (குறைந்தது 10 எழுத்துகள்).")
            )
        return val

    def clean_body(self):
        val = (self.cleaned_data.get("body") or "").strip()
        if len(val) < 40:
            raise forms.ValidationError(
                phrase("Share a bit more detail (at least 40 characters) so others can learn or help.", "மற்றவர்களுக்குப் பயன்படும் வகையில் குறைந்தது 40 எழுத்துகளில் உங்கள் அனுபவத்தைப் பகிருங்கள்.")
            )
        return val


class StoryCommentForm(AriaInvalidMixin, forms.ModelForm):
    parent = forms.IntegerField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = StoryComment
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(
                attrs={
                    "class": "control thread-input",
                    "rows": 2,
                    "maxlength": 2000,
                    "autocomplete": "off",
                    "required": True,
                }
            )
        }

    def clean_body(self):
        body = (self.cleaned_data.get("body") or "").strip()
        if not body:
            raise forms.ValidationError(phrase("Write a comment first.", "முதலில் ஒரு கருத்தை எழுதுங்கள்."))
        return body

    def clean_parent(self):
        return self.cleaned_data.get("parent") or None


class MemberProfileForm(AriaInvalidMixin, forms.ModelForm):
    display_name = forms.CharField(
        max_length=80,
        required=True,
        label="Display name",
        widget=forms.TextInput(attrs={"class": "control", "autocomplete": "name"}),
    )

    class Meta:
        model = MemberProfile
        fields = (
            "role",
            "headline",
            "district",
            "category",
            "experience_band",
            "bio",
            "portfolio_url",
            "dm_policy",
            "is_public",
            "email_dm_alerts",
        )
        widgets = {
            "role": forms.Select(attrs={"class": "control"}),
            "headline": forms.TextInput(attrs={"class": "control", "maxlength": 120}),
            "district": forms.Select(attrs={"class": "control"}),
            "category": forms.Select(attrs={"class": "control"}),
            "experience_band": forms.Select(attrs={"class": "control"}),
            "bio": forms.Textarea(attrs={"class": "control", "rows": 4, "maxlength": 600}),
            "portfolio_url": forms.URLInput(attrs={"class": "control", "maxlength": 240, "placeholder": "https://..."}),
            "dm_policy": forms.Select(attrs={"class": "control"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        if user is not None and not self.is_bound:
            self.fields["display_name"].initial = (user.first_name or "").strip()

    def clean_display_name(self):
        name = " ".join((self.cleaned_data.get("display_name") or "").split())
        if not name:
            raise forms.ValidationError(phrase("Enter a display name.", "காட்சிப் பெயரை உள்ளிடவும்."))
        if _blocked_hits(name):
            raise forms.ValidationError(
                phrase(
                    "Remove phone numbers or blocked words from your display name.",
                    "பெயரில் தொலைபேசி எண் அல்லது தடைசெய்யப்பட்ட சொற்களைச் சேர்க்க வேண்டாம்.",
                )
            )
        return name


class DirectRequestForm(AriaInvalidMixin, forms.Form):
    body = forms.CharField(
        max_length=1200,
        widget=forms.Textarea(attrs={"class": "control", "rows": 4, "maxlength": 1200}),
    )


class DirectMessageForm(AriaInvalidMixin, forms.Form):
    body = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={"class": "control", "rows": 3, "maxlength": 2000}),
    )

