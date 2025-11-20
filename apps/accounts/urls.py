from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('student/login/', views.student_login_view, name='student_login'),
    path('role/login/', views.role_login_view, name='role_login'),

    # dashboards
    path('student/dashboard/', views.student_dashboard_view, name='student_dashboard'),
    path('faculty/dashboard/', views.faculty_dashboard_view, name='faculty_dashboard'),
    path('hod/dashboard/', views.hod_dashboard_view, name='hod_dashboard'),
    path('principal/dashboard/', views.principal_dashboard_view, name='principal_dashboard'),
    path('management/dashboard/', views.management_dashboard_view, name='management_dashboard'),
    path('management/control-panel/', views.management_control_panel, name='management_control_panel'),


    # logout
    path('logout/', views.logout_view, name='logout'),

]
