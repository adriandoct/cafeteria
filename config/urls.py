"""
URL configuration for config project.
"""
from django.contrib import admin
from django.http import HttpResponse, JsonResponse
from django.urls import path, include

FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="14" fill="#1e293b"/>'
    '<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" font-size="36">☕</text>'
    '</svg>'
)


def favicon_view(request):
    response = HttpResponse(FAVICON_SVG, content_type="image/svg+xml")
    response["Cache-Control"] = "public, max-age=86400"
    return response


def health_check(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path('favicon.ico', favicon_view, name='favicon'),
    path('health/', health_check, name='health_check'),
    path('admin/', admin.site.urls),
    path('pensiones/', include('pensiones.urls')),
    path('', include('miapp.urls')),
]
