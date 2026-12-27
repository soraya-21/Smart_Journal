from django.http import JsonResponse


class HealthCheckMiddleware:
    """Answer /api/health/ before host validation, so platform health checks that
    hit the instance by IP or an internal hostname are not rejected by ALLOWED_HOSTS."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/api/health/":
            return JsonResponse({"status": "ok"})
        return self.get_response(request)
