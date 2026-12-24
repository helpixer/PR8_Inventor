from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import EquipmentForm
from .models import Equipment


@require_http_methods(["GET", "POST"])
def index(request):
    form = EquipmentForm(request.POST if request.method == "POST" else None)
    saved = None
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        item, created = Equipment.objects.get_or_create(
            code=data["code"], defaults={"name": data["name"], "room": data["room"]}
        )
        if created:
            return redirect(f"/?saved={item.pk}")
        form.add_error("code", "Цей інвентарний номер уже зареєстровано.")
    if request.method == "GET":
        key = request.GET.get("saved", "")
        if key.isascii() and key.isdigit() and len(key) <= 18:
            saved = Equipment.objects.filter(pk=int(key)).first()
    return render(request, "index.html", {"form": form, "saved": saved},
                  status=400 if form.errors else 200)


def health(request):
    return JsonResponse({"service": "entry", "total": Equipment.objects.count()})
