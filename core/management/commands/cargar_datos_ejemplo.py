from django.conf import settings
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from cuentas.models import Usuario
from cuentas.permisos import GERENTE, MECANICO, OPERARIO
from equipos.models import Equipo, TipoEquipo
from explotacion import parametros

USUARIOS = [
    ("gerente1", "Gerente 1", GERENTE),
    ("mecanico_a", "Mecánico A", MECANICO),
    ("operario1", "Operario 1", OPERARIO),
]

NOMBRE_EXPLOTACION = "Explotación de ejemplo"

Estado = Equipo.Estado

# Denominación, familia, marca, modelo y estado
EQUIPOS = [
    ("Tractor grande", "Tractor", "John Deere", "6400", Estado.ACTIVO),
    ("Tractor viejo", "Tractor", "Ebro", "6100", Estado.EN_REPARACION),
    ("Cosechadora", "Cosechadora", "Claas", "Dominator 98", Estado.ACTIVO),
    ("Sembradora de 3 metros", "Sembradora", "Gil", "S-300", Estado.ACTIVO),
    ("Remolque basculante", "Remolque", "Teymo", "RB-8", Estado.ACTIVO),
    ("Arado de vertedera", "Apero de labranza", "Naud", "tres rejas", Estado.BAJA),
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
        self.crear_equipos()
        parametros.guardar(parametros.NOMBRE, NOMBRE_EXPLOTACION, None)
        self.stdout.write("Datos de ejemplo cargados.")

    def crear_usuarios(self):
        for username, nombre, perfil in USUARIOS:
            usuario = Usuario.objects.create_user(
                username=username,
                password=settings.DATOS_EJEMPLO_CLAVE,
                first_name=nombre,
            )
            usuario.groups.add(Group.objects.get(name=perfil))

    def crear_equipos(self):
        for denominacion, familia, marca, modelo, estado in EQUIPOS:
            fecha_baja = timezone.localdate() if estado == Estado.BAJA else None
            Equipo.objects.create(
                denominacion=denominacion,
                familia=TipoEquipo.objects.get(nombre=familia),
                marca=marca,
                modelo=modelo,
                estado=estado,
                fecha_baja=fecha_baja,
            )
