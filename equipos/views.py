from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from cuentas.permisos import GERENTE, MECANICO, PERFILES, PerfilRequeridoMixin

from .forms import EquipoForm, FiltroEquiposForm, ObservacionesForm, TipoEquipoForm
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
    paginate_by = 10

    def get_queryset(self):
        equipos = Equipo.objects.select_related("familia")
        equipos = equipos.order_by("denominacion", "pk")
        self.filtro = FiltroEquiposForm(self.request.GET)
        # Con un filtro no válido se muestra el listado por defecto
        datos = self.filtro.cleaned_data if self.filtro.is_valid() else {}
        nombre = datos.get("nombre")
        familia = datos.get("familia")
        estado = datos.get("estado")

        if nombre:
            equipos = equipos.filter(
                Q(denominacion__icontains=nombre)
                | Q(marca__icontains=nombre)
                | Q(modelo__icontains=nombre)
            )
        if familia:
            equipos = equipos.filter(familia=familia)

        if not estado:
            equipos = equipos.exclude(estado=Equipo.Estado.BAJA)
        elif estado != FiltroEquiposForm.TODOS:
            equipos = equipos.filter(estado=estado)
        return equipos

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["filtro"] = self.filtro
        return contexto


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


class EquipoBaja(PerfilRequeridoMixin, View):
    """Baja lógica: el equipo no se borra, conserva su historial (EQ-04, RN-05)."""

    perfiles = (GERENTE,)

    def get_equipo(self):
        en_uso = Equipo.objects.exclude(estado=Equipo.Estado.BAJA)
        return get_object_or_404(en_uso, pk=self.kwargs["pk"])

    def get(self, request, pk):
        contexto = {"equipo": self.get_equipo()}
        return render(request, "equipos/equipo_baja.html", contexto)

    def post(self, request, pk):
        equipo = self.get_equipo()
        equipo.estado = Equipo.Estado.BAJA
        equipo.fecha_baja = timezone.localdate()
        equipo.save()
        messages.success(request, "Equipo dado de baja.")
        return redirect("equipo_ficha", pk=equipo.pk)


class EquipoReactivar(PerfilRequeridoMixin, View):
    """Devuelve al inventario un equipo dado de baja (EQ-04)."""

    perfiles = (GERENTE,)

    def post(self, request, pk):
        equipo = get_object_or_404(Equipo, pk=pk, estado=Equipo.Estado.BAJA)
        equipo.estado = Equipo.Estado.ACTIVO
        equipo.fecha_baja = None
        equipo.save()
        messages.success(request, "Equipo reactivado.")
        return redirect("equipo_ficha", pk=equipo.pk)
