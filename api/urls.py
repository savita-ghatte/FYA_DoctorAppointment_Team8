from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),
    path('doctors/', views.doctors_list, name='doctors'),
    path('patients/', views.patients_list, name='patients'),
    path('doctors/<int:pk>/status/', views.doctor_status, name='doctor_status'),
    path('departments/', views.departments_view, name='departments'),
    path('specializations/', views.specializations_view, name='specializations'),
    path('appointments/', views.appointments_view, name='appointments'),
    path('appointments/<int:pk>/status/', views.appointment_status, name='appointment_status'),
    path('dashboard/stats/', views.dashboard_stats, name='dashboard_stats'),
    path('conversations/', views.conversations_view, name='conversations'),
    path('conversations/<int:pk>/messages/', views.conversation_messages, name='conversation_messages'),
    path('prescriptions/', views.digital_prescriptions_view, name='digital_prescriptions'),
    path('prescriptions/<int:pk>/', views.digital_prescription_detail_view, name='digital_prescription_detail'),
    path('vitals/', views.vitals_view, name='vitals'),
    path('password-reset/request/', views.password_reset_request_view, name='password_reset_request'),
    path('password-reset/requests/', views.admin_password_reset_requests_list, name='admin_password_reset_requests_list'),
    path('password-reset/requests/<int:pk>/action/', views.admin_password_reset_action, name='admin_password_reset_action'),
    path('password-reset/force-change/', views.force_password_change_view, name='force_password_change'),
]

