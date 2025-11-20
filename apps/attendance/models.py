from django.db import models
from apps.accounts.models import Student  # ✅ Import the real Student model
from apps.academics.models import Subject


class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='attendance_subject', null=True, blank=True)
    attendance_date = models.DateField()
    sessions = models.JSONField()  # e.g. {"period_1": "Present", "period_2": "Absent"}

    def __str__(self):
        return f"{self.student.user.username} - {self.attendance_date}"
