from django.urls import path

from . import views

urlpatterns = [
    path("familias/", views.FamiliaLista.as_view(), name="familias"),
    path("familias/nueva/", views.FamiliaAlta.as_view(), name="familia_alta"),
]