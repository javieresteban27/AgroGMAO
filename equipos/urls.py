from django.urls import path

from . import views

urlpatterns = [
    path("familias/", views.FamiliaLista.as_view(), name="familias"),
    path("familias/nueva/", views.FamiliaAlta.as_view(), name="familia_alta"),
    path(
        "familias/<int:pk>/editar/",
        views.FamiliaEdicion.as_view(),
        name="familia_edicion",
    ),
    path("", views.EquipoLista.as_view(), name="equipos"),
    path("nuevo/", views.EquipoAlta.as_view(), name="equipo_alta"),
    path("<int:pk>/", views.EquipoFicha.as_view(), name="equipo_ficha"),
    path("<int:pk>/editar/", views.EquipoEdicion.as_view(), name="equipo_edicion"),
    path(
        "<int:pk>/observaciones/",
        views.EquipoObservaciones.as_view(),
        name="equipo_observaciones",
    ),
    path("<int:pk>/baja/", views.EquipoBaja.as_view(), name="equipo_baja"),
    path(
        "<int:pk>/reactivar/",
        views.EquipoReactivar.as_view(),
        name="equipo_reactivar",
    ),
]
