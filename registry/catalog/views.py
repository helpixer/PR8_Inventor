from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET

from .models import Equipment


@require_GET
def index(request):
    room = request.GET.get("room", "").strip()
    items = Equipment.objects.order_by("-created_at", "-pk")
    total = items.count()
    if room:
        items = items.filter(room=room)
    return render(request, "index.html", {"items": items, "total": total, "room": room})


def health(request):
    return JsonResponse({"service": "registry", "total": Equipment.objects.count()})
