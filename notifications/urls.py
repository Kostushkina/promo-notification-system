# notifications/urls.py
from django.urls import path
from . import api

urlpatterns = [
    path('api/promos/<int:promo_id>/stats/', api.promo_stats, name='promo_stats'),
    path('api/promos/stats/all/', api.all_promos_stats, name='all_promos_stats'),
]