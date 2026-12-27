from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import FormView

from cuentas.permisos import GERENTE, PerfilRequeridoMixin

from . import parametros
from .forms import DatosExplotacionForm


class DatosExplotacion(PerfilRequeridoMixin, FormView):
    perfiles = (GERENTE,)
    form_class = DatosExplotacionForm
    template_name = "explotacion/datos_form.html"
    success_url = reverse_lazy("datos_explotacion")

    def get_initial(self):
        return {
            "nombre": parametros.leer(parametros.NOMBRE),
            "moneda": parametros.leer(parametros.MONEDA),
        }

    def form_valid(self, form):
        form.guardar(self.request.user)
        messages.success(self.request, "Datos de la explotación guardados.")
        return super().form_valid(form)
