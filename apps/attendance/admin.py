from django.contrib import admin
from django.db import models
from django_json_widget.widgets import JSONEditorWidget  # Optional: makes JSON editing visual
from .models import Attendance

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'attendance_date', 'display_sessions')
    list_filter = ('attendance_date', 'subject__department', 'student__department')
    search_fields = ('student__user__username', 'student__user__registration_number', 'subject__subjectName')
    date_hierarchy = 'attendance_date'
    ordering = ('-attendance_date',)

    formfield_overrides = {
        models.JSONField: {'widget': JSONEditorWidget},  # ✅ makes sessions editable as key-value
    }

    def display_sessions(self, obj):
        """Display session info cleanly in the list view."""
        return ', '.join([f"{k}: {v}" for k, v in obj.sessions.items()])
    display_sessions.short_description = "Sessions"
