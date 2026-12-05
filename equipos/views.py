from django.db.models import Count
from django.views.generic import ListView

from cuentas.permisos import GERENTE, PerfilRequeridoMixin

from .models import TipoEquipo

class FamiliaLista(PerfilRequeridoMixin, ListView):
    perfiles = (GERENTE,)
    template_name = "equipos/familia_lista.html"
    context_object_name = "familias"

    def get_queryset(self):
        return TipoEquipo.objects.annotate(num_equipos=Count("equipos")).order_by(
            "-activa", "nombre"
        )