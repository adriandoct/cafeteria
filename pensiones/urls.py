# pensiones/urls.py
from django.urls import path
from . import views

app_name = "pensiones"

urlpatterns = [
    path("cola/", views.cola_pensiones, name="cola_pensiones"),
    path("nuevo/", views.nuevo, name="nuevo"),
]

