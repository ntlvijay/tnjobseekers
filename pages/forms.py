from django import forms

from moderation.models import SiteFeedback
from pages.language import phrase
from seekers.forms import AriaInvalidMixin
from seekers.models import _blocked_hits


class FeedbackForm(AriaInvalidMixin, forms.ModelForm):
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "visually-hidden",
                "tabindex": "-1",
                "autocomplete": "off",
                "aria-hidden": "true",
            }
        ),
    )

    class Meta:
        model = SiteFeedback
        fields = ("name", "email", "body")
        widgets = {
            "name": forms.TextInput(attrs={"class": "control", "maxlength": 80, "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"class": "control", "autocomplete": "email"}),
            "body": forms.Textarea(attrs={"class": "control", "rows": 5, "maxlength": 2000}),
        }

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if not name:
            raise forms.ValidationError(phrase("Enter your name.", "உங்கள் பெயரை உள்ளிடவும்."))
        return name

    def clean_email(self):
        return (self.cleaned_data.get("email") or "").strip().lower()

    def clean_body(self):
        body = (self.cleaned_data.get("body") or "").strip()
        if len(body) < 10:
            raise forms.ValidationError(
                phrase("Write a little more so staff can understand.", "பணியாளர்கள் புரிந்துகொள்ளும்படி இன்னும் சிறிது எழுதுங்கள்.")
            )
        hits = _blocked_hits(body)
        if hits:
            raise forms.ValidationError(
                phrase(
                    "Remove blocked wording before sending: ",
                    "அனுப்புவதற்கு முன் தடைசெய்யப்பட்ட சொற்களை நீக்குங்கள்: ",
                )
                + ", ".join(sorted(set(hits)))
            )
        return body
