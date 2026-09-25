from django import template

register = template.Library()


@register.filter
def in_lang(label, lang):
    text = str(label)
    if " / " not in text:
        return text
    english, tamil = text.split(" / ", 1)
    return tamil if lang == "ta" else english
