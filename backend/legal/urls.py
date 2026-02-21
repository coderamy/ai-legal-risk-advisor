"""
URL configuration for legal app
"""
from django.urls import path
from . import views

app_name = 'legal'

urlpatterns = [
    path('contracts/analyze', views.analyze_contract, name='analyze_contract'),
    path('contracts/status', views.service_status, name='service_status'),
    path('contracts/history', views.analysis_history, name='analysis_history'),
    path('contracts/<int:analysis_id>', views.analysis_detail, name='analysis_detail'),
]
