from django.contrib.auth import views as vistas_auth
from django.urls import path

from . import views

urlpatterns = [
    path(
        "entrar/",
        vistas_auth.LoginView.as_view(
            template_name="cuentas/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("salir/", vistas_auth.LogoutView.as_view(), name="logout"),
    path("usuarios/", views.UsuarioLista.as_view(), name="usuarios"),
    path("usuarios/nuevo/", views.UsuarioAlta.as_view(), name="usuario_alta"),
    path(
        "usuarios/<int:pk>/editar/",
        views.UsuarioEdicion.as_view(),
        name="usuario_edicion",
    ),
    path("contrasena/", views.CambiarContrasena.as_view(), name="cambiar_contrasena"),
    path(
        "usuarios/<int:pk>/contrasena/",
        views.RestablecerContrasena.as_view(),
        name="usuario_contrasena",
    ),
]
