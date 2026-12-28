from django import forms

from . import parametros
from .models import ClaseActividad


class DatosExplotacionForm(forms.Form):
    nombre = forms.CharField(
        label="Nombre de la explotación",
        max_length=40,
        widget=forms.TextInput(attrs={"class": "form-control form-control-lg"}),
    )
    moneda = forms.ChoiceField(
        label="Moneda",
        choices=parametros.MONEDAS,
        widget=forms.Select(attrs={"class": "form-select form-select-lg"}),
    )

    def guardar(self, usuario):
        parametros.guardar(parametros.NOMBRE, self.cleaned_data["nombre"], usuario)
        parametros.guardar(parametros.MONEDA, self.cleaned_data["moneda"], usuario)


class ClaseActividadForm(forms.ModelForm):
    class Meta:
        model = ClaseActividad
        fields = ["nombre", "tarifa", "activa"]
        labels = {"nombre": "Nombre", "activa": "Activa"}
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control form-control-lg"}),
            "tarifa": forms.NumberInput(
                attrs={"class": "form-control form-control-lg", "min": "0"}
            ),
            "activa": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        simbolo = parametros.simbolo_moneda()
        self.fields["tarifa"].label = f"Tarifa por hora ({simbolo})"

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"]
        repetidas = ClaseActividad.objects.filter(nombre__iexact=nombre)
        if repetidas.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe una clase con ese nombre.")
        return nombre
