from django.contrib import messages
from django.db.models import Count
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from cuentas.permisos import GERENTE, MECANICO, PERFILES, PerfilRequeridoMixin

from .forms import EquipoForm, ObservacionesForm, TipoEquipoForm
from .models import Equipo, TipoEquipo


class FamiliaLista(PerfilRequeridoMixin, ListView):
    perfiles = (GERENTE,)
    template_name = "equipos/familia_lista.html"
    context_object_name = "familias"

    def get_queryset(self):
        return TipoEquipo.objects.annotate(num_equipos=Count("equipos")).order_by(
            "-activa", "nombre"
        )


class FamiliaAlta(PerfilRequeridoMixin, CreateView):
    perfiles = (GERENTE,)
    form_class = TipoEquipoForm
    template_name = "equipos/familia_form.html"
    success_url = reverse_lazy("familias")

    def form_valid(self, form):
        form.instance.creado_por = self.request.user
        messages.success(self.request, "Familia creada.")
        return super().form_valid(form)


class FamiliaEdicion(PerfilRequeridoMixin, UpdateView):
    perfiles = (GERENTE,)
    model = TipoEquipo
    form_class = TipoEquipoForm
    template_name = "equipos/familia_form.html"
    success_url = reverse_lazy("familias")

    def form_valid(self, form):
        messages.success(self.request, "Cambios guardados.")
        return super().form_valid(form)


class EquipoLista(PerfilRequeridoMixin, ListView):
    perfiles = PERFILES
    template_name = "equipos/equipo_lista.html"
    context_object_name = "equipos"

    def get_queryset(self):
        return Equipo.objects.select_related("familia")


class EquipoAlta(PerfilRequeridoMixin, CreateView):
    perfiles = (GERENTE,)
    form_class = EquipoForm
    template_name = "equipos/equipo_form.html"
    success_url = reverse_lazy("equipos")

    def form_valid(self, form):
        form.instance.creado_por = self.request.user
        messages.success(self.request, "Equipo creado.")
        return super().form_valid(form)


class EquipoFicha(PerfilRequeridoMixin, DetailView):
    perfiles = PERFILES
    queryset = Equipo.objects.select_related("familia")
    template_name = "equipos/equipo_ficha.html"
    context_object_name = "equipo"


class EquipoEdicion(PerfilRequeridoMixin, UpdateView):
    perfiles = (GERENTE,)
    model = Equipo
    form_class = EquipoForm
    template_name = "equipos/equipo_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Cambios guardados.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("equipo_ficha", args=[self.object.pk])


class EquipoObservaciones(PerfilRequeridoMixin, UpdateView):
    perfiles = (MECANICO, GERENTE)
    model = Equipo
    form_class = ObservacionesForm
    template_name = "equipos/observaciones_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Observaciones guardadas.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("equipo_ficha", args=[self.object.pk])
