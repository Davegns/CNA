from django.db import connection
from django.http import JsonResponse


def healthz(request):
    """Dependency-free probe used by the hosting platform's health check."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        return JsonResponse({"status": "unhealthy"}, status=503)
    return JsonResponse({"status": "ok"})
