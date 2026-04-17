from django.db import models


class User(models.Model):
    GENDER_CHOICES = [
        ('male', 'Мужской'),
        ('female', 'Женский'),
    ]

    id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=255, verbose_name="ФИО")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    email = models.EmailField(unique=True, verbose_name="Email")
    city = models.CharField(max_length=100, verbose_name="Город")
    age = models.IntegerField(null=True, blank=True, verbose_name="Возраст")
    gender = models.CharField(
        max_length=10, choices=GENDER_CHOICES, default='male'
    )
    interests = models.JSONField(default=list, verbose_name="Интересы")
    push_enabled = models.BooleanField(
        default=True, verbose_name="Push-уведомления"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


class Promo(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('active', 'Активна'),
        ('expired', 'Завершена'),
    ]

    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255, verbose_name="Название акции")
    description = models.TextField(verbose_name="Описание")
    discount_percent = models.IntegerField(verbose_name="Скидка %")
    category = models.CharField(
        max_length=100, verbose_name="Категория товаров"
    )
    start_date = models.DateField(verbose_name="Дата начала")
    end_date = models.DateField(verbose_name="Дата окончания")
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='draft'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    def update_status(self):
        """Автоматически обновляет статус акции на основе дат."""
        today = timezone.now().date()

        if self.status == 'draft':
            # Черновик не меняем автоматически
            return

        if self.end_date < today:
            self.status = 'expired'
        elif self.start_date <= today <= self.end_date:
            self.status = 'active'
        elif self.start_date > today:
            self.status = 'draft'  # еще не началась

        self.save()

    def __str__(self):
        return f"{self.title} - {self.discount_percent}%"

    class Meta:
        verbose_name = "Акция"
        verbose_name_plural = "Акции"


class Segment(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, verbose_name="Название сегмента")
    description = models.TextField(
        blank=True, null=True, verbose_name="Описание"
    )
    rules = models.JSONField(default=dict, verbose_name="Правила сегментации")
    user_count = models.IntegerField(
        default=0, verbose_name="Количество пользователей"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Сегмент"
        verbose_name_plural = "Сегменты"


class Notification(models.Model):
    CHANNEL_CHOICES = [
        ('push', 'Push-уведомление'),
        ('email', 'Email'),
    ]
    STATUS_CHOICES = [
        ('pending', 'В очереди'),
        ('sent', 'Отправлено'),
        ('failed', 'Ошибка'),
    ]

    id = models.AutoField(primary_key=True)
    promo = models.ForeignKey(
        Promo, on_delete=models.CASCADE, related_name='notifications'
    )
    segment = models.ForeignKey(
        Segment, on_delete=models.CASCADE, related_name='notifications'
    )
    channel = models.CharField(
        max_length=20, choices=CHANNEL_CHOICES, default='push'
    )
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    body = models.TextField(verbose_name="Текст уведомления")
    scheduled_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending'
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.promo.title} - {self.status}"

    class Meta:
        verbose_name = "Уведомление"
        verbose_name_plural = "Уведомления"


class PushLog(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='push_logs'
    )
    notification = models.ForeignKey(
        Notification, on_delete=models.CASCADE, related_name='push_logs'
    )
    delivered = models.BooleanField(default=False, verbose_name="Доставлено")
    opened = models.BooleanField(default=False, verbose_name="Открыто")
    delivered_at = models.DateTimeField(null=True, blank=True)
    opened_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.full_name} - {self.notification.promo.title}"

    class Meta:
        verbose_name = "Лог отправки"
        verbose_name_plural = "Логи отправки"
