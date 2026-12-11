from django.contrib import messages
from django.contrib.auth.views import PasswordChangeView
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, FormView, ListView, UpdateView

from .forms import (
    CambiarContrasenaForm,
    RestablecerContrasenaForm,
    UsuarioAltaForm,
    UsuarioEdicionForm,
)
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


class UsuarioAlta(PerfilRequeridoMixin, CreateView):
    perfiles = (GERENTE,)
    form_class = UsuarioAltaForm
    template_name = "cuentas/usuario_form.html"
    success_url = reverse_lazy("usuarios")

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(
            self.request, "Usuario creado. Su contraseña inicial es temporal."
        )
        return respuesta


class UsuarioEdicion(PerfilRequeridoMixin, UpdateView):
    perfiles = (GERENTE,)
    model = Usuario
    form_class = UsuarioEdicionForm
    template_name = "cuentas/usuario_form.html"
    success_url = reverse_lazy("usuarios")

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(self.request, "Cambios guardados.")
        return respuesta


class CambiarContrasena(PasswordChangeView):
    form_class = CambiarContrasenaForm
    template_name = "cuentas/contrasena_form.html"
    success_url = reverse_lazy("inicio")

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(self.request, "Contraseña cambiada.")
        return respuesta


class RestablecerContrasena(PerfilRequeridoMixin, FormView):
    perfiles = (GERENTE,)
    form_class = RestablecerContrasenaForm
    template_name = "cuentas/contrasena_form.html"
    success_url = reverse_lazy("usuarios")

    def get_form_kwargs(self):
        # La propia se cambia en su pantalla, y un gerente no toca superusuarios
        usuarios = Usuario.objects.exclude(pk=self.request.user.pk)
        if not self.request.user.is_superuser:
            usuarios = usuarios.exclude(is_superuser=True)
        kwargs = super().get_form_kwargs()
        kwargs["user"] = get_object_or_404(usuarios, pk=self.kwargs["pk"])
        return kwargs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["destino"] = contexto["form"].user
        return contexto

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Contraseña temporal asignada.")
        return super().form_valid(form)
