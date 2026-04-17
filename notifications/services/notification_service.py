from django.utils import timezone
from ..models.notification import Notification
from ..models.push_log import PushLog
from .segment_service import SegmentService


class NotificationService:
    """Сервис для отправки уведомлений (mock-режим)."""

    @staticmethod
    def send_notification(notification: Notification):
        """Отправляет уведомление всем пользователям из сегмента."""
        users = SegmentService.get_users_in_segment(notification.segment)

        # Mock-отправка: создаем записи в логе
        for user in users:
            PushLog.objects.create(
                user=user,
                notification=notification,
                delivered=True,
                delivered_at=timezone.now()
            )

        notification.status = 'sent'
        notification.sent_at = timezone.now()
        notification.save()

        return users.count()
