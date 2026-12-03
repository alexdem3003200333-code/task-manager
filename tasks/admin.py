from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "priority", "completed", "due_date", "date_added")
    list_filter = ("priority", "completed", "owner")
    search_fields = ("title", "description")
