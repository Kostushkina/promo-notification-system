from django.contrib import admin
from .models import User, Promo, Segment, Notification, PushLog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'city', 'push_enabled')
    list_filter = ('city', 'push_enabled', 'gender')
    search_fields = ('full_name', 'email', 'phone')
    readonly_fields = ('created_at',)


@admin.register(Promo)
class PromoAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'title', 'discount_percent', 'category',
        'status', 'start_date', 'end_date'
    )
    list_filter = ('status', 'category', 'start_date')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at',)


@admin.register(Segment)
class SegmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user_count', 'created_at')
    search_fields = ('name',)
    readonly_fields = ('created_at', 'user_count')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'promo', 'segment', 'channel', 'status', 'sent_at'
    )
    list_filter = ('status', 'channel')
    readonly_fields = ('created_at', 'sent_at')


@admin.register(PushLog)
class PushLogAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'notification', 'delivered', 'opened'
    )
    list_filter = ('delivered', 'opened')
    search_fields = ('user__full_name',)
