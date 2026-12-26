from django import forms

from . import parametros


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
