from django.db import models
from apps.academics.models import Subject
from apps.accounts.models import Student

class IAMarks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    ia1 = models.FloatField(default=0)
    ia2 = models.FloatField(default=0)
    ia3 = models.FloatField(default=0)

    @property
    def average(self):
        return round((self.ia1 + self.ia2 + self.ia3) / 3, 2)

    def __str__(self):
        return f"{self.student.user.username} - {self.subject.subjectName}"
