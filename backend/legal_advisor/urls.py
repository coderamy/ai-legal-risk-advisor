"""
URL configuration for legal_advisor project.
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def api_root(request):
    """Root API endpoint - returns service info and links to other endpoints."""
    return JsonResponse({
        'service': 'AI Legal Risk Advisor API',
        'version': '1.0.0',
        'status': 'operational',
        'endpoints': {
            'status': '/api/contracts/status',
            'analyze': '/api/contracts/analyze (POST)',
            'history': '/api/contracts/history',
            'detail': '/api/contracts/<id>',
        },
        'frontend': 'http://localhost:5173'
    })

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', api_root, name='api_root'),
    path('api/', include('legal.urls')),
]
