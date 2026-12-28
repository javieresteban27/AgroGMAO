from django import forms
from django.db.models import Q

from .models import Equipo, TipoEquipo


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


class EquipoForm(forms.ModelForm):
    class Meta:
        model = Equipo
        fields = [
            "denominacion",
            "familia",
            "marca",
            "modelo",
            "numero_serie",
            "fecha_adquisicion",
            "observaciones",
        ]
        labels = {
            "denominacion": "Denominación",
            "familia": "Familia",
            "marca": "Marca",
            "modelo": "Modelo",
            "numero_serie": "Número de serie",
            "fecha_adquisicion": "Fecha de adquisición",
            "observaciones": "Observaciones",
        }
        widgets = {
            "fecha_adquisicion": forms.DateInput(
                attrs={"type": "date"}, format="%Y-%m-%d"
            ),
            "observaciones": forms.Textarea(attrs={"rows": 3}),
        }
        error_messages = {
            "numero_serie": {"unique": "Ya existe un equipo con ese número de serie."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Familias activas y, al editar, la que ya tenga el equipo
        familias = Q(activa=True)
        if self.instance.familia_id:
            familias |= Q(pk=self.instance.familia_id)
        self.fields["familia"].queryset = TipoEquipo.objects.filter(familias)
        for nombre, campo in self.fields.items():
            if nombre == "familia":
                campo.widget.attrs["class"] = "form-select form-select-lg"
            else:
                campo.widget.attrs["class"] = "form-control form-control-lg"


class ObservacionesForm(forms.ModelForm):
    class Meta:
        model = Equipo
        fields = ["observaciones"]
        labels = {"observaciones": "Observaciones"}
        widgets = {
            "observaciones": forms.Textarea(
                attrs={"rows": 4, "class": "form-control form-control-lg"}
            ),
        }


class FiltroEquiposForm(forms.Form):
    nombre = forms.CharField(
        label="Buscar por nombre, marca o modelo",
        required=False,
        widget=forms.TextInput(
            attrs={"type": "search", "class": "form-control form-control-lg"}
        ),
    )
    familia = forms.ModelChoiceField(
        label="Familia",
        queryset=TipoEquipo.objects.all(),
        required=False,
        empty_label="Todas",
        widget=forms.Select(attrs={"class": "form-select form-select-lg"}),
    )
    TODOS = "todos"
    estado = forms.ChoiceField(
        label="Estado",
        required=False,
        choices=[
            ("", "Activos y en reparación"),
            *Equipo.Estado.choices,
            (TODOS, "Todos"),
        ],
        widget=forms.Select(attrs={"class": "form-select form-select-lg"}),
    )
