from django import template
from django.urls import reverse

from pages.seo import localize_path

register = template.Library()


@register.filter
def in_lang(label, lang):
    text = str(label)
    if " / " not in text:
        return text
    english, tamil = text.split(" / ", 1)
    return tamil if lang == "ta" else english


@register.filter
def localized(url, lang):
    return localize_path(url, lang)


@register.simple_tag(takes_context=True)
def lang_url(context, name, *args, **kwargs):
    lang = context.get("ui_lang") or "en"
    return localize_path(reverse(name, args=args, kwargs=kwargs), lang)
