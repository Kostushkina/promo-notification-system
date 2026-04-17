from ..models.user import User
from ..models.segment import Segment


class SegmentService:
    """Сервис для сегментации пользователей по правилам."""

    @staticmethod
    def get_users_in_segment(segment: Segment):
        """Возвращает список пользователей, соответствующих правилам сегмента."""
        rules = segment.rules
        users = User.objects.all()

        # Фильтрация по интересам
        if 'interests' in rules and rules['interests']:
            users = users.filter(interests__contains=rules['interests'])

        # Фильтрация по городу
        if 'city' in rules and rules['city']:
            users = users.filter(city=rules['city'])

        # Фильтрация по возрасту (мин)
        if 'min_age' in rules:
            users = users.filter(age__gte=rules['min_age'])

        # Фильтрация по возрасту (макс)
        if 'max_age' in rules:
            users = users.filter(age__lte=rules['max_age'])

        # Фильтрация по разрешению на push
        if 'push_enabled' in rules:
            users = users.filter(push_enabled=rules['push_enabled'])

        return users

    @staticmethod
    def update_segment_count(segment: Segment):
        """Обновляет количество пользователей в сегменте."""
        count = SegmentService.get_users_in_segment(segment).count()
        segment.user_count = count
        segment.save()
