from django import forms
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Usuario
from .permisos import GERENTE, PERFILES


def gerentes_activos():
    """
    Usuarios activos con el perfil de gerente.
    """
    return Usuario.objects.filter(is_active=True, groups__name=GERENTE)


class UsuarioFormBase(forms.ModelForm):
    perfiles = forms.ModelMultipleChoiceField(
        label="Perfiles",
        queryset=Group.objects.filter(name__in=PERFILES).order_by("name"),
        widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Elige al menos un perfil."},
    )

    class Meta:
        model = Usuario
        fields = ["username", "first_name", "last_name"]
        labels = {
            "username": "Usuario",
            "first_name": "Nombre",
            "last_name": "Apellidos",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        for campo in self.fields.values():
            if isinstance(
                campo.widget, (forms.CheckboxInput, forms.CheckboxSelectMultiple)
            ):
                campo.widget.attrs["class"] = "form-check-input"
            else:
                campo.widget.attrs["class"] = "form-control form-control-lg"

    def save(self, commit=True):
        usuario = super().save(commit=commit)
        if commit:
            usuario.groups.set(self.cleaned_data["perfiles"])
        return usuario


class UsuarioAltaForm(UsuarioFormBase):
    password = forms.CharField(
        label="Contraseña inicial",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Es temporal: la persona deberá cambiarla en su primer acceso.",
    )

    def clean(self):
        datos = super().clean()
        password = datos.get("password")
        if password:
            candidato = Usuario(
                username=datos.get("username", ""),
                first_name=datos.get("first_name", ""),
                last_name=datos.get("last_name", ""),
            )
            try:
                validate_password(password, candidato)
            except ValidationError as error:
                self.add_error("password", error)
        return datos

    def save(self, commit=True):
        self.instance.set_password(self.cleaned_data["password"])
        self.instance.contrasena_temporal = True
        return super().save(commit=commit)


class UsuarioEdicionForm(UsuarioFormBase):
    class Meta(UsuarioFormBase.Meta):
        fields = ["username", "first_name", "last_name", "is_active"]
        labels = {**UsuarioFormBase.Meta.labels, "is_active": "Activo"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["perfiles"].initial = list(
                self.instance.groups.values_list("pk", flat=True)
            )

    def clean(self):
        datos = super().clean()
        perfiles = datos.get("perfiles")
        activo = datos.get("is_active")
        if perfiles is None or activo is None:
            return datos
        seguira_de_gerente = activo and perfiles.filter(name=GERENTE).exists()
        es_gerente_ahora = gerentes_activos().filter(pk=self.instance.pk).exists()
        quedan_otros = gerentes_activos().exclude(pk=self.instance.pk).exists()
        if es_gerente_ahora and not seguira_de_gerente and not quedan_otros:
            raise ValidationError("Tiene que quedar al menos un gerente activo.")
        return datos


class CambiarContrasenaForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs["class"] = "form-control form-control-lg"

    def clean(self):
        datos = super().clean()
        nueva = datos.get("new_password1")
        if nueva and nueva == datos.get("old_password"):
            self.add_error(
                "new_password1", "La contraseña nueva tiene que ser distinta."
            )
        return datos

    def save(self, commit=True):
        self.user.contrasena_temporal = False
        return super().save(commit=commit)


class RestablecerContrasenaForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs["class"] = "form-control form-control-lg"

    def save(self, commit=True):
        self.user.contrasena_temporal = True
        return super().save(commit=commit)
