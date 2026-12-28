from django.conf import settings
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cuentas.models import Usuario
from cuentas.permisos import GERENTE, MECANICO, OPERARIO

USUARIOS = [
    ("gerente1", "Gerente 1", GERENTE),
    ("mecanico_a", "Mecánico A", MECANICO),
    ("operario1", "Operario 1", OPERARIO),
]


class Command(BaseCommand):
    help = "Carga datos ficticios en una instalación vacía (CF-06)."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DATOS_EJEMPLO:
            self.stdout.write("Datos de ejemplo desactivados.")
            return
        if Usuario.objects.exists():
            self.stdout.write("Ya hay datos: no se carga nada.")
            return
        if not settings.DATOS_EJEMPLO_CLAVE:
            raise CommandError("Falta la variable DJANGO_CLAVE_EJEMPLO.")
        self.crear_usuarios()
        self.stdout.write("Datos de ejemplo cargados.")

    def crear_usuarios(self):
        for username, nombre, perfil in USUARIOS:
            usuario = Usuario.objects.create_user(
                username=username,
                password=settings.DATOS_EJEMPLO_CLAVE,
                first_name=nombre,
            )
            usuario.groups.add(Group.objects.get(name=perfil))
