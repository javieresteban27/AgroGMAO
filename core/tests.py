from io import StringIO

from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import TestCase, override_settings  # sustituye a TestCase
from django.urls import reverse

from cuentas.models import Usuario
from cuentas.permisos import GERENTE, MECANICO, OPERARIO
from equipos.models import Equipo
from explotacion import parametros


class InicioTests(TestCase):
    def setUp(self):
        usuario = Usuario.objects.create_user(username="luis", password="clave-123")
        self.client.force_login(usuario)

    def test_inicio_responde_y_conecta_con_la_base_de_datos(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "AgroGMAO")
        self.assertContains(respuesta, "PostgreSQL")

    def test_usa_la_plantilla_base_mobile_first(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, '<html lang="es">')
        self.assertContains(respuesta, 'name="viewport"')
        self.assertContains(respuesta, "navbar-toggler")

    def test_bootstrap_se_sirve_en_local(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertNotContains(respuesta, "cdn.")
        self.assertIsNotNone(finders.find("core/vendor/bootstrap/bootstrap.min.css"))
        self.assertIsNotNone(
            finders.find("core/vendor/bootstrap/bootstrap.bundle.min.js")
        )

    def test_inicio_solo_admite_lectura(self):
        respuesta = self.client.post(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 405)


class AccesoSinSesionTests(TestCase):
    def test_el_inicio_redirige_al_login_si_no_hay_sesion(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertRedirects(respuesta, f"{reverse('login')}?next={reverse('inicio')}")


@override_settings(DATOS_EJEMPLO=True, DATOS_EJEMPLO_CLAVE="clave-de-prueba")
class DatosEjemploTests(TestCase):
    def cargar(self):
        call_command("cargar_datos_ejemplo", stdout=StringIO())

    def test_crea_un_usuario_ficticio_por_perfil(self):
        self.cargar()
        casos = [
            ("gerente1", GERENTE),
            ("mecanico_a", MECANICO),
            ("operario1", OPERARIO),
        ]

        for username, perfil in casos:
            with self.subTest(username=username):
                usuario = Usuario.objects.get(username=username)
                self.assertTrue(usuario.groups.filter(name=perfil).exists())
                self.assertTrue(usuario.check_password("clave-de-prueba"))

    def test_volver_a_cargar_no_duplica(self):
        self.cargar()
        self.cargar()
        self.assertEqual(Usuario.objects.count(), 3)

    def test_no_toca_una_instalacion_con_usuarios(self):
        Usuario.objects.create_user(username="ana", password="Clave-123")
        self.cargar()
        self.assertEqual(Usuario.objects.count(), 1)

    @override_settings(DATOS_EJEMPLO=False)
    def test_desactivados_no_crean_nada(self):
        self.cargar()
        self.assertFalse(Usuario.objects.exists())

    def test_crea_equipos_en_los_tres_estados(self):
        self.cargar()
        self.assertEqual(Equipo.objects.count(), 6)
        estados = set(Equipo.objects.values_list("estado", flat=True))
        self.assertEqual(estados, set(Equipo.Estado.values))

    def test_pone_un_nombre_de_explotacion_ficticio(self):
        self.cargar()
        nombre = parametros.leer(parametros.NOMBRE)
        self.assertEqual(nombre, "Explotación de ejemplo")
