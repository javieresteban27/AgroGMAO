from django.urls import path

from . import views

urlpatterns = [
    path("datos/", views.DatosExplotacion.as_view(), name="datos_explotacion"),
    path("clases/", views.ClaseLista.as_view(), name="clases"),
    path("clases/nueva/", views.ClaseAlta.as_view(), name="clase_alta"),
    path("clases/<int:pk>/editar/", views.ClaseEdicion.as_view(), name="clase_edicion"),
]
