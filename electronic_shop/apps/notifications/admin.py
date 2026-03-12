from django.contrib import admin

# Register your models here.
# notifications/admin.py
from django.contrib import admin
from .models import Notification

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("phone", "status", "created_at")
    search_fields = ("phone", "message")
    list_filter = ("status", "created_at")