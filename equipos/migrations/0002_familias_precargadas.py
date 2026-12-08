from django.db import migrations

FAMILIAS = [
    "Apero de labranza",
    "Cosechadora",
    "Empacadora",
    "Pulverizador",
    "Remolque",
    "Sembradora",
    "Tractor",
]

def crear_familias(apps, schema_editor):
    TipoEquipo = apps.get_model("equipos", "TipoEquipo")
    for nombre in FAMILIAS:
        TipoEquipo.objects.get_or_create(nombre=nombre)

class Migration(migrations.Migration):
    dependencies = [
        ("equipos", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(crear_familias, migrations.RunPython.noop),
    ]