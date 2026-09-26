from django.shortcuts import redirect


def index(request):
    return redirect("seekers:list", permanent=True)


def detail(request, slug):
    return redirect("seekers:list", permanent=True)
