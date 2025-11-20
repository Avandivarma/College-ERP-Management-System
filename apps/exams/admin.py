from django.contrib import admin
from .models import IAMarks


@admin.register(IAMarks)
class IAMarksAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'ia1', 'ia2', 'ia3', 'average_display')
    list_filter = ('subject',)  # ✅ removed 'dept'
    search_fields = ('student__user__username', 'subject__subjectName')

    def average_display(self, obj):
        return obj.average
    average_display.short_description = 'Average Marks'
