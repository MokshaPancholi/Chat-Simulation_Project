# Chat_Simulation_App/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Main chat interface
    path('', views.chat_view, name='chat'),

    # Basic chat operations
    path('api/send/', views.send_message, name='send_message'),
    path('api/messages/', views.get_messages, name='get_messages'),
    path('api/statistics/', views.get_statistics, name='statistics'),
    path('api/clear/', views.clear_messages, name='clear_messages'),

    # NEW: AI Security Analysis Endpoints (Degree-Level)
    path('api/ai-analysis/', views.ai_security_analysis, name='ai_analysis'),
    path('api/attack-simulation/', views.attack_simulation, name='attack_simulation'),
    path('api/security-report/', views.security_report, name='security_report'),
]