from django.contrib import admin
from .models import User, Student, Faculty, HOD, Principal, ManagementProfile

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'role', 'registration_number', 'is_active')
    list_filter = ('role', 'is_active', 'is_staff')

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'section', 'semester')

@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'designation', 'employee_id')

@admin.register(HOD)
class HODAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'office_room')

@admin.register(Principal)
class PrincipalAdmin(admin.ModelAdmin):
    list_display = ('user', 'office_address', 'phone_number')

@admin.register(ManagementProfile)
class ManagementProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'privileges')


