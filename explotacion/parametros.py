"""Lectura y escritura de los datos de la explotación (CF-01)."""

from .models import Parametro

NOMBRE = "nombre_explotacion"
MONEDA = "moneda"

MONEDAS = [
    ("EUR", "Euro (€)"),
    ("USD", "Dólar estadounidense ($)"),
    ("GBP", "Libra esterlina (£)"),
]

SIMBOLOS = {"EUR": "€", "USD": "$", "GBP": "£"}

POR_DEFECTO = {NOMBRE: "", MONEDA: "EUR"}


def leer(clave):
    parametro = Parametro.objects.filter(clave=clave).first()
    return parametro.valor if parametro else POR_DEFECTO.get(clave, "")


def guardar(clave, valor, usuario):
    parametro, _ = Parametro.objects.get_or_create(
        clave=clave, defaults={"creado_por": usuario}
    )
    parametro.valor = valor
    parametro.save()


def simbolo_moneda():
    return SIMBOLOS.get(leer(MONEDA), "€")
