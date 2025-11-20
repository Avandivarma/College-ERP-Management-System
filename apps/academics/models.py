from django.db import models
from apps.accounts.models import Faculty  # 👈 Use the existing Faculty profile
from apps.accounts.models import Student  # If needed for attendance
# (Subject is already in this file)


# -----------------------------
# SUBJECT MODEL
# -----------------------------
class Subject(models.Model):
    subjectId = models.AutoField(primary_key=True)
    subjectName = models.CharField(max_length=100)
    subjectCode = models.CharField(max_length=20)
    department = models.CharField(max_length=50)
    semester = models.SmallIntegerField()
    value = models.IntegerField(default=3)
    maxMarks = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.subjectName} ({self.subjectCode})"


# -----------------------------
# FACULTY SUBJECT ASSIGNMENT
# -----------------------------
class FacultySubject(models.Model):
    SECTION_CHOICES = [('A', 'A'), ('B', 'B'), ('C', 'C')]
    SUBJECT_TYPE_CHOICES = [('THEORY', 'Theory'), ('LAB', 'Lab')]

    section = models.CharField(max_length=1, choices=SECTION_CHOICES)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)  # 👈 Correct: using accounts Faculty
    subject_type = models.CharField(max_length=10, choices=SUBJECT_TYPE_CHOICES)

    def __str__(self):
        return f"{self.subject.subjectName} - {self.section} ({self.subject_type})"


# -----------------------------
# SYLLABUS TRACKING
# -----------------------------
class Syllabus(models.Model):
    subject = models.OneToOneField(Subject, on_delete=models.CASCADE)
    total_units = models.PositiveIntegerField(default=5)
    completed_units = models.PositiveIntegerField(default=0)

    @property
    def remaining_units(self):
        return self.total_units - self.completed_units

    @property
    def completion_percent(self):
        if self.total_units == 0:
            return 0
        return round((self.completed_units / self.total_units) * 100, 2)

    def __str__(self):
        return f"Syllabus for {self.subject.subjectName}"


# -----------------------------
# LECTURE SCHEDULE
# -----------------------------
class LectureSchedule(models.Model):
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)  # 👈 correct Faculty
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    section = models.CharField(max_length=10)

    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.subject.subjectName} ({self.section}) - {self.date}"
