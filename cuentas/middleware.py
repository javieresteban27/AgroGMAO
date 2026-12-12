from django.shortcuts import redirect
from django.urls import reverse


class ContrasenaTemporalMiddleware:
    """Con una contraseña temporal solo sep uede cambiarla o salir (US-04)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario = request.user
        if usuario.is_authenticated and usuario.contrasena_temporal:
            permitidas = (reverse("cambiar_contrasena"), reverse("logout"))
            if request.path not in permitidas:
                return redirect("cambiar_contrasena")
        return self.get_response(request)
