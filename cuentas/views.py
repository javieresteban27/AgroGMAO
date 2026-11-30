from django.views.generic import ListView, CreateView, UpdateView
from django.contrib import messages
from django.urls import reverse_lazy

from .models import Usuario
from .permisos import GERENTE, PerfilRequeridoMixin
from .forms import UsuarioAltaForm, UsuarioEdicionForm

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