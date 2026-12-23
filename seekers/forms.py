from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from moderation.models import ContentReport
from pages.language import phrase
from seekers.models import Comment, JobRequest


class RegisterForm(UserCreationForm):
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
        if User.objects.filter(username__iexact=email).exists():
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


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "control")

    def clean_username(self):
        return self.cleaned_data["username"].strip().lower()


class JobRequestForm(forms.ModelForm):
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

    def clean_situation(self):
        return self.cleaned_data.get("situation") or JobRequest.Situation.OPEN


class CommentForm(forms.ModelForm):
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


class ReportForm(forms.Form):
    reason = forms.ChoiceField(choices=ContentReport.Reason.choices)
    detail = forms.CharField(required=False, max_length=400, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "control")

