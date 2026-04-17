# notifications/api.py
# notifications/api.py (в начало файла)
# notifications/api.py (добавьте в начало)
from django.utils import timezone
from .models import Segment
from .services.notification_service import NotificationService
from .models import User, Promo, PushLog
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
    # notifications/api.py (добавьте в конец файла)

@require_http_methods(["GET"])
def filter_users(request):
    """
    API для фильтрации пользователей:
    - По городу (?city=Москва)
    - По интересам (?interests=электроника)
    - По возрасту (?min_age=18&max_age=30)
    - По разрешению на push (?push_enabled=true)
    """
    users = User.objects.all()

    # Фильтр по городу
    city = request.GET.get('city')
    if city:
        users = users.filter(city__icontains=city)

    # Фильтр по интересам
    interests = request.GET.get('interests')
    if interests:
        users = users.filter(interests__contains=interests)

    # Фильтр по возрасту (мин)
    min_age = request.GET.get('min_age')
    if min_age:
        users = users.filter(age__gte=int(min_age))

    # Фильтр по возрасту (макс)
    max_age = request.GET.get('max_age')
    if max_age:
        users = users.filter(age__lte=int(max_age))

    # Фильтр по разрешению на push
    push_enabled = request.GET.get('push_enabled')
    if push_enabled:
        if push_enabled.lower() == 'true':
            users = users.filter(push_enabled=True)
        elif push_enabled.lower() == 'false':
            users = users.filter(push_enabled=False)

    result = []
    for user in users:
        result.append({
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "phone": user.phone,
            "city": user.city,
            "age": user.age,
            "interests": user.interests,
            "push_enabled": user.push_enabled,
        })

    return JsonResponse({"users": result, "count": users.count()}, status=200)


@require_http_methods(["GET"])
def get_user_detail(request, user_id):
    """API для получения детальной информации о пользователе."""
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return JsonResponse({"error": "Пользователь не найден"}, status=404)

    data = {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "city": user.city,
        "age": user.age,
        "gender": user.gender,
        "interests": user.interests,
        "push_enabled": user.push_enabled,
        "created_at": user.created_at,
    }
    return JsonResponse(data, status=200)
    # notifications/api.py (добавьте в конец файла)

import json
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
@require_http_methods(["POST"])
def send_test_notification(request):
    """
    API для отправки тестового уведомления.
    POST: {"user_id": 1, "title": "Тест", "body": "Привет!"}
    """
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Неверный JSON"}, status=400)

    user_id = data.get('user_id')
    title = data.get('title', 'Тестовое уведомление')
    body = data.get('body', 'Это тестовое уведомление')

    if not user_id:
        return JsonResponse({"error": "user_id обязателен"}, status=400)

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return JsonResponse({"error": "Пользователь не найден"}, status=404)

    # Создаем тестовую акцию
    test_promo = Promo.objects.create(
        title=f"Тестовая акция для {user.full_name}",
        description="Тестовая акция для отладки",
        discount_percent=0,
        category="test",
        start_date=timezone.now().date(),
        end_date=timezone.now().date(),
        status="active"
    )

    # Создаем тестовый сегмент
    test_segment = Segment.objects.create(
        name=f"Тестовый сегмент для {user.full_name}",
        rules={"user_id": user_id}
    )

    # Создаем уведомление
    notification = Notification.objects.create(
        promo=test_promo,
        segment=test_segment,
        title=title,
        body=body,
        status='pending'
    )

    # Отправляем уведомление
    sent_count = NotificationService.send_notification(notification)

    result = {
        "status": "success",
        "message": f"Тестовое уведомление отправлено пользователю {user.full_name}",
        "user_id": user.id,
        "user_name": user.full_name,
        "notification_id": notification.id,
        "sent_to": sent_count
    }

    return JsonResponse(result, status=200)
    # notifications/api.py (добавьте в конец файла)

@require_http_methods(["POST"])
def update_all_promos_status(request):
    """API для обновления статуса всех акций."""
    promos = Promo.objects.all()
    updated_count = 0

    for promo in promos:
        old_status = promo.status
        promo.update_status()
        if old_status != promo.status:
            updated_count += 1

    return JsonResponse({
        "status": "success",
        "total_promos": promos.count(),
        "updated_count": updated_count,
        "message": f"Обновлено {updated_count} акций"
    }, status=200)


@require_http_methods(["GET"])
def get_active_promos(request):
    """API для получения списка активных акций."""
    active_promos = Promo.objects.filter(status='active')
    result = []

    for promo in active_promos:
        result.append({
            "id": promo.id,
            "title": promo.title,
            "description": promo.description,
            "discount_percent": promo.discount_percent,
            "category": promo.category,
            "end_date": promo.end_date,
        })

    return JsonResponse({"active_promos": result, "count": len(result)}, status=200)