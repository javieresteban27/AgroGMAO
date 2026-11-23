from django.views.generic import ListView

from .models import Usuario
from .permisos import GERENTE, PerfilRequeridoMixin

class UsuarioLista(PerfilRequeridoMixin, ListView):
    perfiles = (GERENTE,)
    template_name = "cuentas/usuario_lista.html"
    context_object_name = "usuarios"

    def get_queryset(self):
        return Usuario.objects.prefetch_related("groups").order_by(
            "-is_active", "first_name", "username"
        )