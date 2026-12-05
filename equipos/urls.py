from django.urls import path

from . import views

urlpatterns = [
    path("familias/", views.FamiliaLista.as_view(), name="familias"),
]