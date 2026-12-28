from decimal import Decimal

from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from cuentas.models import Usuario
from cuentas.permisos import GERENTE, MECANICO, OPERARIO

from . import parametros
from .forms import DatosExplotacionForm
from .models import ClaseActividad, Parametro


class ParametroTests(TestCase):
    def test_se_guarda_y_se_recupera_por_clave(self):
        Parametro.objects.create(clave="nombre_explotacion", valor="Finca Revilla")
        parametro = Parametro.objects.get(pk="nombre_explotacion")
        self.assertEqual(parametro.valor, "Finca Revilla")

    def test_texto_muestra_clave_y_valor(self):
        parametro = Parametro(clave="moneda", valor="EUR")
        self.assertEqual(str(parametro), "moneda = EUR")


class ClaseActividadTests(TestCase):
    def test_hay_clases_precargadas(self):
        nombres = set(ClaseActividad.objects.values_list("nombre", flat=True))
        self.assertLessEqual({"Taller", "Extras", "Nocturnas"}, nombres)

    def test_nace_activa(self):
        clase = ClaseActividad.objects.create(nombre="Campo", tarifa=Decimal("22.00"))
        self.assertTrue(clase.activa)

    def test_nombre_unico(self):
        # "Taller" ya viene precargada por la migración 0002
        with self.assertRaises(IntegrityError):
            ClaseActividad.objects.create(nombre="Taller", tarifa=Decimal("25.00"))

    def test_tarifa_no_puede_ser_negativa(self):
        clase = ClaseActividad(nombre="Campo", tarifa=Decimal("-1.00"))
        with self.assertRaises(ValidationError):
            clase.full_clean()

    def test_texto_muestra_nombre_y_tarifa(self):
        clase = ClaseActividad(nombre="Nocturnas", tarifa=Decimal("25.00"))
        self.assertEqual(str(clase), "Nocturnas (25.00 €/h)")


class TrazabilidadTests(TestCase):
    def test_registra_fecha_de_creacion_y_de_modificacion(self):
        clase = ClaseActividad.objects.create(nombre="Campo", tarifa=Decimal("22.00"))
        creado = clase.creado_en
        self.assertIsNotNone(creado)
        clase.tarifa = Decimal("25.00")
        clase.save()
        clase.refresh_from_db()
        self.assertEqual(clase.creado_en, creado)
        self.assertGreaterEqual(clase.modificado_en, creado)

    def test_creado_por_es_opcional(self):
        clase = ClaseActividad.objects.create(nombre="Campo", tarifa=Decimal("22.00"))
        self.assertIsNone(clase.creado_por)

    def test_no_se_puede_borrar_un_usuario_con_registros(self):
        usuario = Usuario.objects.create_user(username="ana", password="clave-123")
        ClaseActividad.objects.create(
            nombre="Campo", tarifa=Decimal("22.00"), creado_por=usuario
        )
        with self.assertRaises(ProtectedError):
            usuario.delete()


class DatosExplotacionTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(username="ana", password="Clave-123")

    def guardar(self, nombre):
        formulario = DatosExplotacionForm({"nombre": nombre, "moneda": "EUR"})
        self.assertTrue(formulario.is_valid(), formulario.errors)
        formulario.guardar(self.usuario)

    def test_guarda_el_nombre_y_la_moneda(self):
        self.guardar("Finca Villangómez")
        self.assertEqual(parametros.leer(parametros.NOMBRE), "Finca Villangómez")
        self.assertEqual(parametros.leer(parametros.MONEDA), "EUR")

    def test_volver_a_guardar_actualiza_sin_duplicar(self):
        self.guardar("Finca Villangómez")
        self.guardar("Finca Santa María")
        self.assertEqual(parametros.leer(parametros.NOMBRE), "Finca Santa María")
        self.assertEqual(Parametro.objects.count(), 2)

    def test_sin_datos_la_moneda_es_el_euro(self):
        self.assertEqual(parametros.leer(parametros.MONEDA), "EUR")

    def test_exige_el_nombre(self):
        formulario = DatosExplotacionForm({"nombre": "", "moneda": "EUR"})
        self.assertIn("nombre", formulario.errors)


class PantallaDatosExplotacionTests(TestCase):
    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(
            username=f"u-{perfil}", password="Clave-123"
        )
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def test_el_gerente_guarda_y_ve_los_datos(self):
        self.entrar_como(GERENTE)
        url = reverse("datos_explotacion")
        respuesta = self.client.post(
            url, {"nombre": "Finca Villangómez", "moneda": "EUR"}, follow=True
        )
        self.assertRedirects(respuesta, url)
        self.assertContains(respuesta, 'value="Finca Villangómez"')

    def test_los_demas_perfiles_no_pueden_ver_ni_cambiar(self):
        url = reverse("datos_explotacion")
        for perfil in (MECANICO, OPERARIO):
            with self.subTest(perfil=perfil):
                self.entrar_como(perfil)
                self.assertEqual(self.client.get(url).status_code, 403)
                respuesta = self.client.post(
                    url, {"nombre": "Finca Santa María", "moneda": "EUR"}
                )
                self.assertEqual(respuesta.status_code, 403)
            self.assertFalse(Parametro.objects.exists())


class CabeceraTests(TestCase):
    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(
            username=f"u-{perfil}", password="Clave-123"
        )
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def assert_cabecera(self, nombre):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(
            respuesta,
            f'<a class="navbar-brand text-truncate" href="/">{nombre}</a>',
            html=True,
        )

    def test_sin_datos_muestra_el_nombre_de_la_aplicacion(self):
        self.entrar_como(GERENTE)
        self.assert_cabecera("AgroGMAO")

    def test_muestra_el_nombre_de_la_explotacion(self):
        Parametro.objects.create(clave=parametros.NOMBRE, valor="Finca Villangómez")
        self.entrar_como(OPERARIO)
        self.assert_cabecera("Finca Villangómez")

    def test_el_enlace_del_menu_es_solo_para_el_gerente(self):
        url = reverse("datos_explotacion")
        self.entrar_como(MECANICO)
        self.assertNotContains(self.client.get(reverse("inicio")), url)
        self.entrar_como(GERENTE)
        self.assertContains(self.client.get(reverse("inicio")), url)


class ListaDeClasesTests(TestCase):
    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(
            username=f"u-{perfil}", password="Clave-123"
        )
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def test_el_gerente_ve_las_tarifas_en_euros(self):
        self.entrar_como(GERENTE)
        respuesta = self.client.get(reverse("clases"))
        self.assertContains(respuesta, "Nocturnas")
        self.assertContains(respuesta, "30,00 €")

    def test_usa_la_moneda_de_la_explotacion(self):
        Parametro.objects.create(clave=parametros.MONEDA, valor="GBP")
        self.entrar_como(GERENTE)
        self.assertContains(self.client.get(reverse("clases")), "30,00 £")

    def test_las_desactivadas_salen_al_final(self):
        ClaseActividad.objects.filter(nombre="Extras").update(activa=False)
        self.entrar_como(GERENTE)
        clases = self.client.get(reverse("clases")).context["clases"]
        self.assertEqual(
            [clase.nombre for clase in clases], ["Nocturnas", "Taller", "Extras"]
        )

    def test_los_demas_perfiles_no_ven_las_tarifas(self):
        for perfil in (MECANICO, OPERARIO):
            with self.subTest(perfil=perfil):
                self.entrar_como(perfil)
                respuesta = self.client.get(reverse("clases"))
                self.assertEqual(respuesta.status_code, 403)


class AltaDeClasesTests(TestCase):
    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)
        return usuario

    def crear(self, nombre, tarifa):
        datos = {"nombre": nombre, "tarifa": tarifa, "activa": "on"}
        return self.client.post(reverse("clase_alta"), datos)

    def test_el_gerente_crea_una_clase(self):
        gerente = self.entrar_como(GERENTE)
        self.assertRedirects(self.crear("Campo", "22.50"), reverse("clases"))
        clase = ClaseActividad.objects.get(nombre="Campo")
        self.assertEqual(clase.tarifa, Decimal("22.50"))
        self.assertEqual(clase.creado_por, gerente)

    def test_no_se_repite_el_nombre_aunque_cambien_las_mayusculas(self):
        self.entrar_como(GERENTE)
        respuesta = self.crear("TALLER", "22.00")
        self.assertContains(respuesta, "Ya existe una clase con ese nombre.")
        self.assertEqual(
            ClaseActividad.objects.filter(nombre__iexact="taller").count(), 1
        )

    def test_rechaza_una_tarifa_negativa(self):
        self.entrar_como(GERENTE)
        respuesta = self.crear("Campo", "-1")
        self.assertIn("tarifa", respuesta.context["form"].errors)
        self.assertFalse(ClaseActividad.objects.filter(nombre="Campo").exists())

    def test_quien_no_es_gerente_no_puede_crear(self):
        self.entrar_como(MECANICO)
        self.assertEqual(self.crear("Campo", "22.00").status_code, 403)
        self.assertFalse(ClaseActividad.objects.filter(nombre="Campo").exists())


class EdicionDeClasesTests(TestCase):
    def setUp(self):
        self.clase = ClaseActividad.objects.get(nombre="Taller")
        self.url = reverse("clase_edicion", args=[self.clase.pk])

    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def test_el_gerente_cambia_nombre_y_tarifa(self):
        self.entrar_como(GERENTE)
        datos = {"nombre": "Taller propio", "tarifa": "21.50", "activa": "on"}
        self.assertRedirects(self.client.post(self.url, datos), reverse("clases"))
        self.clase.refresh_from_db()
        self.assertEqual(self.clase.nombre, "Taller propio")
        self.assertEqual(self.clase.tarifa, Decimal("21.50"))

    def test_desactivar_conserva_la_clase(self):
        self.entrar_como(GERENTE)
        # Una casilla sin marcar no se envía
        self.client.post(self.url, {"nombre": "Taller", "tarifa": "20.00"})
        self.clase.refresh_from_db()
        self.assertFalse(self.clase.activa)

    def test_no_se_puede_borrar(self):
        self.entrar_como(GERENTE)
        self.assertEqual(self.client.delete(self.url).status_code, 405)
        self.assertTrue(ClaseActividad.objects.filter(pk=self.clase.pk).exists())

    def test_quien_no_es_gerente_no_puede_editar(self):
        self.entrar_como(MECANICO)
        self.assertEqual(self.client.get(self.url).status_code, 403)
