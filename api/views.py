import os
import socket

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def home(request):
    """Root endpoint returning application metadata."""
    app_name = os.environ.get('APP_NAME', settings.APP_NAME)
    app_env = os.environ.get('APP_ENV', settings.APP_ENV)
    app_version = os.environ.get('APP_VERSION', settings.APP_VERSION)

    return JsonResponse(
        {
            'message': f'Welcome to {app_name}',
            'app': app_name,
            'environment': app_env,
            'version': app_version,
            'hostname': socket.gethostname(),
        }
    )


@require_GET
def health(request):
    """Health check endpoint returning service status."""
    return JsonResponse(
        {
            'status': 'healthy',
            'app': os.environ.get('APP_NAME', settings.APP_NAME),
        },
        status=200,
    )
