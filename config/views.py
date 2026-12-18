from django.http import JsonResponse


def api_root(request):
    """Small landing response so opening the base URL in a browser is not a 404."""
    return JsonResponse(
        {
            "name": "Healthcare Backend API",
            "endpoints": {
                "register": "/api/auth/register/",
                "login": "/api/auth/login/",
                "patients": "/api/patients/",
                "doctors": "/api/doctors/",
                "mappings": "/api/mappings/",
            },
            "docs": "See the README for setup and request examples.",
        }
    )
