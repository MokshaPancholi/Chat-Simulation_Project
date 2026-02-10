# Chat_Simulation_App/urls.py
"""
URL Configuration for Secure Chat Application
"""

from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Chat interface
    path('chat/', views.chat_view, name='chat'),

    # API endpoints
    path('api/send/', views.send_message, name='send_message'),
    path('api/messages/', views.get_messages, name='get_messages'),
    path('api/user-info/', views.get_user_info, name='user_info'),
    path('api/statistics/', views.get_statistics, name='statistics'),
    path('api/clear/', views.clear_messages, name='clear_messages'),

    # Security analysis endpoints
    path('api/ai-analysis/', views.ai_security_analysis, name='ai_analysis'),
    path('api/security-report/', views.security_report, name='security_report'),
    path('api/encryption-demo/', views.encryption_demo, name='encryption_demo'),
]