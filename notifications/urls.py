# notifications/urls.py
from django.urls import path
from . import api

urlpatterns = [
    path('api/promos/<int:promo_id>/stats/', api.promo_stats, name='promo_stats'),
    path('api/promos/stats/all/', api.all_promos_stats, name='all_promos_stats'),
]
# notifications/urls.py (добавьте строки)
urlpatterns = [
    path('api/promos/<int:promo_id>/stats/', api.promo_stats, name='promo_stats'),
    path('api/promos/stats/all/', api.all_promos_stats, name='all_promos_stats'),
    path('api/users/filter/', api.filter_users, name='filter_users'),  # Новая строка
    path('api/users/<int:user_id>/', api.get_user_detail, name='user_detail'),  # Новая строка
]
# notifications/urls.py (добавьте строку)
urlpatterns = [
    path('api/promos/<int:promo_id>/stats/', api.promo_stats, name='promo_stats'),
    path('api/promos/stats/all/', api.all_promos_stats, name='all_promos_stats'),
    path('api/users/filter/', api.filter_users, name='filter_users'),
    path('api/users/<int:user_id>/', api.get_user_detail, name='user_detail'),
    path('api/notifications/test/', api.send_test_notification, name='test_notification'),  # Новая строка
]