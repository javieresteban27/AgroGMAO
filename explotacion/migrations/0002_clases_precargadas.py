from decimal import Decimal

from django.db import migrations

# Tarifas orientativas en €/h: el gerente las cambia desde la aplicación
CLASES = [
    ("Taller", Decimal("20.00")),
    ("Extras", Decimal("25.00")),
    ("Nocturnas", Decimal("30.00")),
]


def crear_clases(apps, schema_editor):
    ClaseActividad = apps.get_model("explotacion", "ClaseActividad")
    for nombre, tarifa in CLASES:
        ClaseActividad.objects.get_or_create(nombre=nombre, defaults={"tarifa": tarifa})


class Migration(migrations.Migration):
    dependencies = [
        ("explotacion", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(crear_clases, migrations.RunPython.noop),
    ]