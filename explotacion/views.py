from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, FormView, ListView, UpdateView

from cuentas.permisos import GERENTE, PerfilRequeridoMixin

from . import parametros
from .forms import ClaseActividadForm, DatosExplotacionForm
from .models import ClaseActividad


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


class ClaseLista(PerfilRequeridoMixin, ListView):
    perfiles = (GERENTE,)
    template_name = "explotacion/clase_lista.html"
    context_object_name = "clases"

    def get_queryset(self):
        return ClaseActividad.objects.order_by("-activa", "nombre")

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["simbolo"] = parametros.simbolo_moneda()
        return contexto


class ClaseAlta(PerfilRequeridoMixin, CreateView):
    perfiles = (GERENTE,)
    form_class = ClaseActividadForm
    template_name = "explotacion/clase_form.html"
    success_url = reverse_lazy("clases")

    def form_valid(self, form):
        form.instance.creado_por = self.request.user
        messages.success(self.request, "Clase de actividad creada.")
        return super().form_valid(form)


class ClaseEdicion(PerfilRequeridoMixin, UpdateView):
    perfiles = (GERENTE,)
    model = ClaseActividad
    form_class = ClaseActividadForm
    template_name = "explotacion/clase_form.html"
    success_url = reverse_lazy("clases")

    def form_valid(self, form):
        messages.success(self.request, "Cambios guardados.")
        return super().form_valid(form)
