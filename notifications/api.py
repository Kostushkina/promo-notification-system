# notifications/api.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Promo, PushLog
from django.db.models import Count, Q


@require_http_methods(["GET"])
def promo_stats(request, promo_id):
    """
    API для получения статистики по акции:
    - Количество отправленных уведомлений
    - Количество доставленных
    - Количество открытых
    - Процент открытий
    """
    try:
        promo = Promo.objects.get(id=promo_id)
    except Promo.DoesNotExist:
        return JsonResponse({"error": "Акция не найдена"}, status=404)

    logs = PushLog.objects.filter(notification__promo=promo)

    total_sent = logs.count()
    delivered_count = logs.filter(delivered=True).count()
    opened_count = logs.filter(opened=True).count()

    open_rate = 0
    if delivered_count > 0:
        open_rate = round((opened_count / delivered_count) * 100, 2)

    stats = {
        "promo_id": promo.id,
        "promo_title": promo.title,
        "total_sent": total_sent,
        "delivered": delivered_count,
        "opened": opened_count,
        "open_rate_percent": open_rate,
    }

    return JsonResponse(stats, status=200)


@require_http_methods(["GET"])
def all_promos_stats(request):
    """API для получения статистики по всем акциям."""
    promos = Promo.objects.all()
    result = []

    for promo in promos:
        logs = PushLog.objects.filter(notification__promo=promo)
        total_sent = logs.count()
        delivered_count = logs.filter(delivered=True).count()
        opened_count = logs.filter(opened=True).count()

        open_rate = 0
        if delivered_count > 0:
            open_rate = round((opened_count / delivered_count) * 100, 2)

        result.append({
            "promo_id": promo.id,
            "promo_title": promo.title,
            "status": promo.status,
            "total_sent": total_sent,
            "delivered": delivered_count,
            "opened": opened_count,
            "open_rate_percent": open_rate,
        })

    return JsonResponse({"promos": result}, status=200)