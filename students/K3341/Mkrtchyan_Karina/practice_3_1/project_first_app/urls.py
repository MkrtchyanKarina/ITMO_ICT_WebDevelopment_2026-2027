from django.urls import path

from .views import owner_detail

urlpatterns = [path('owner/<int:owner_id>/', owner_detail, name='owner-detail')]
