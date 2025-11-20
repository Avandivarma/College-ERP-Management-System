from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=20,
        choices=[
            ('MANAGEMENT', 'Management'),
            ('FACULTY', 'Faculty'),
            ('HOD', 'HOD'),
            ('PRINCIPAL', 'Principal'),
            ('STUDENT', 'Student')
        ],
        default='STUDENT'
    )

    registration_number = models.CharField(max_length=50, unique=True, null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def save(self, *args, **kwargs):
        # Hash raw password automatically
        if self.password and not self.password.startswith('pbkdf2_'):
            self.set_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username or self.email} ({self.role})"


# --------------------------
# Student Profile
# --------------------------
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    department = models.CharField(max_length=100)
    section = models.CharField(max_length=10)
    semester = models.PositiveIntegerField()
    year_of_joining = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"Student: {self.user.username} ({self.department})"


# --------------------------
# Faculty Profile
# --------------------------
class Faculty(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='faculty_profile')
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    employee_id = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return f"Faculty: {self.user.username} ({self.department})"
    

# --------------------------
# HOD Profile
# --------------------------
class HOD(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='hod_profile')
    department = models.CharField(max_length=100)
    office_room = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return f"HOD: {self.user.username} ({self.department})"


# --------------------------
# Principal Profile
# --------------------------
class Principal(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='principal_profile')
    office_address = models.CharField(max_length=255, null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return f"Principal: {self.user.username}"


# --------------------------
# Management Profile (optional)
# --------------------------
class ManagementProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='management_profile')
    privileges = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Management: {self.user.username}"

