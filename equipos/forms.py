from django import forms

from .models import TipoEquipo

class TipoEquipoForm(forms.ModelForm):
    class Meta:
        model = TipoEquipo
        fields = ["nombre", "activa"]
        labels = {"nombre": "Nombre", "activa": "Activa"}
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control form-control-lg"}),
            "activa": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"]
        repetidas = TipoEquipo.objects.filter(nombre__iexact=nombre)
        if repetidas.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe una familia con ese nombre.")
        return nombre
