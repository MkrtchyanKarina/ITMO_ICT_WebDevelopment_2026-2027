from django.shortcuts import get_object_or_404, render

from .models import CarOwner


def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner.objects.prefetch_related('licenses', 'ownerships__car'), pk=owner_id)
    return render(request, 'owner.html', {'owner': owner})
