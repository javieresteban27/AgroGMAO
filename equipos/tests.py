from datetime import date

from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from cuentas.models import Usuario
from cuentas.permisos import GERENTE, MECANICO, OPERARIO, PERFILES

from .forms import EquipoForm
from .models import Equipo, TipoEquipo


class TipoEquipoTests(TestCase):
    def test_nace_activa(self):
        familia = TipoEquipo.objects.create(nombre="Retroexcavadora")
        self.assertTrue(familia.activa)

    def test_nombre_unico(self):
        # "Tractor" ya viene precargada por la migración 0002
        with self.assertRaises(IntegrityError):
            TipoEquipo.objects.create(nombre="Tractor")

    def test_texto_es_el_nombre(self):
        self.assertEqual(str(TipoEquipo(nombre="Cosechadora")), "Cosechadora")


class FamiliasPrecargadasTests(TestCase):
    def test_hay_familias_precargadas(self):
        nombres = set(TipoEquipo.objects.values_list("nombre", flat=True))
        self.assertLessEqual(
            {"Tractor", "Cosechadora", "Apero de labranza"},
            nombres,
        )


class EquipoTests(TestCase):
    def setUp(self):
        self.familia = TipoEquipo.objects.get(nombre="Tractor")

    def test_nace_activo(self):
        equipo = Equipo.objects.create(
            denominacion="Tractor grande", familia=self.familia
        )
        self.assertEqual(equipo.estado, Equipo.Estado.ACTIVO)

    def test_serie_unica_si_se_informa(self):
        Equipo.objects.create(
            denominacion="A", familia=self.familia, numero_serie="X123"
        )
        with self.assertRaises(IntegrityError):
            Equipo.objects.create(
                denominacion="B", familia=self.familia, numero_serie="X123"
            )

    def test_varios_equipos_pueden_no_tener_serie(self):
        Equipo.objects.create(denominacion="A", familia=self.familia)
        Equipo.objects.create(denominacion="B", familia=self.familia)
        self.assertEqual(Equipo.objects.count(), 2)

    def test_no_se_puede_borrar_una_familia_con_equipos(self):
        Equipo.objects.create(denominacion="A", familia=self.familia)
        with self.assertRaises(ProtectedError):
            self.familia.delete()

    def test_texto_es_la_denominacion(self):
        equipo = Equipo(denominacion="Tractor viejo", familia=self.familia)
        self.assertEqual(str(equipo), "Tractor viejo")

    def test_los_estados_son_activo_en_reparacion_y_baja(self):
        self.assertEqual(set(Equipo.Estado.values), {"activo", "en_reparacion", "baja"})

    def test_la_base_de_datos_rechaza_una_baja_sin_fecha(self):
        with self.assertRaises(IntegrityError):
            Equipo.objects.create(
                denominacion="A", familia=self.familia, estado=Equipo.Estado.BAJA
            )

    def test_una_baja_con_fecha_es_valida(self):
        equipo = Equipo.objects.create(
            denominacion="A",
            familia=self.familia,
            estado=Equipo.Estado.BAJA,
            fecha_baja=date(2026, 11, 21),
        )
        self.assertEqual(equipo.estado, Equipo.Estado.BAJA)

    def test_la_validacion_de_formularios_rechaza_una_baja_sin_fecha(self):
        equipo = Equipo(
            denominacion="A", familia=self.familia, estado=Equipo.Estado.BAJA
        )
        with self.assertRaises(ValidationError):
            equipo.full_clean()

    def test_todo_equipo_necesita_una_familia(self):
        with self.assertRaises(IntegrityError):
            Equipo.objects.create(denominacion="A")


class ListaDeFamiliasTests(TestCase):
    def setUp(self):
        self.gerente = Usuario.objects.create_superuser(
            username="ana", password="Clave-123"
        )
        self.gerente.groups.add(Group.objects.get(name=GERENTE))
        self.client.force_login(self.gerente)
        self.familia = TipoEquipo.objects.get(nombre="Tractor")

    def test_la_lista_muestra_cuantos_equipos_tiene_cada_familia(self):
        Equipo.objects.create(denominacion="A", familia=self.familia)
        respuesta = self.client.get(reverse("familias"))
        cuentas = {f.nombre: f.num_equipos for f in respuesta.context["familias"]}
        self.assertEqual(cuentas["Tractor"], 1)
        self.assertEqual(cuentas["Remolque"], 0)

    def test_quien_no_es_gerente_no_ve_la_lista(self):
        mecanico = Usuario.objects.create_user(username="luis", password="Clave-123")
        mecanico.groups.add(Group.objects.get(name=MECANICO))
        self.client.force_login(mecanico)
        self.assertEqual(self.client.get(reverse("familias")).status_code, 403)


class AltaDeFamiliasTests(TestCase):
    def setUp(self):
        self.gerente = Usuario.objects.create_user(username="ana", password="Clave-123")
        self.gerente.groups.add(Group.objects.get(name=GERENTE))
        self.client.force_login(self.gerente)

    def test_el_gerente_anade_una_familia(self):
        respuesta = self.client.post(
            reverse("familia_alta"), {"nombre": "Retroexcavadora", "activa": "on"}
        )
        self.assertRedirects(respuesta, reverse("familias"))
        nueva = TipoEquipo.objects.get(nombre="Retroexcavadora")
        self.assertTrue(nueva.activa)
        self.assertEqual(nueva.creado_por, self.gerente)

    def test_no_se_repite_el_nombre_aunque_cambien_las_mayusculas(self):
        respuesta = self.client.post(
            reverse("familia_alta"), {"nombre": "TRACTOR", "activa": "on"}
        )
        self.assertContains(respuesta, "Ya existe una familia con ese nombre.")
        self.assertEqual(TipoEquipo.objects.filter(nombre__iexact="tractor").count(), 1)

    def test_quien_no_es_gerente_no_puede_dar_de_alta(self):
        mecanico = Usuario.objects.create_user(username="luis", password="Clave-123")
        mecanico.groups.add(Group.objects.get(name=MECANICO))
        self.client.force_login(mecanico)
        self.assertEqual(self.client.get(reverse("familia_alta")).status_code, 403)


class EdicionDeFamiliasTests(TestCase):
    def setUp(self):
        self.gerente = Usuario.objects.create_user(username="ana", password="Clave-123")
        self.gerente.groups.add(Group.objects.get(name=GERENTE))
        self.client.force_login(self.gerente)
        self.familia = TipoEquipo.objects.get(nombre="Tractor")
        self.url = reverse("familia_edicion", args=[self.familia.pk])

    def test_el_gerente_cambia_el_nombre(self):
        respuesta = self.client.post(self.url, {"nombre": "Tractores", "activa": "on"})
        self.assertRedirects(respuesta, reverse("familias"))
        self.familia.refresh_from_db()
        self.assertEqual(self.familia.nombre, "Tractores")

    def test_una_familia_con_equipos_se_desactiva_y_los_conserva(self):
        equipo = Equipo.objects.create(denominacion="A", familia=self.familia)
        # Una casilla sin marcar no se envía en el formulario
        respuesta = self.client.post(self.url, {"nombre": "Tractor"})
        self.assertRedirects(respuesta, reverse("familias"))
        self.familia.refresh_from_db()
        equipo.refresh_from_db()
        self.assertFalse(self.familia.activa)
        self.assertEqual(equipo.familia, self.familia)

    def test_quien_no_es_gerente_no_puede_editar(self):
        mecanico = Usuario.objects.create_user(username="luis", password="Clave-123")
        mecanico.groups.add(Group.objects.get(name=MECANICO))
        self.client.force_login(mecanico)
        self.assertEqual(self.client.get(self.url).status_code, 403)


class FormularioDeEquipoTests(TestCase):
    def setUp(self):
        self.familia = TipoEquipo.objects.get(nombre="Tractor")

    def datos(self, **cambios):
        datos = {"denominacion": "Tractor grande", "familia": self.familia.pk}
        datos.update(cambios)
        return datos

    def test_exige_denominacion_y_familia(self):
        formulario = EquipoForm({})
        self.assertIn("denominacion", formulario.errors)
        self.assertIn("familia", formulario.errors)

    def test_sin_numero_de_serie_se_guarda_como_nulo(self):
        formulario = EquipoForm(self.datos(numero_serie=""))
        self.assertTrue(formulario.is_valid(), formulario.errors)
        self.assertIsNone(formulario.save().numero_serie)

    def test_rechaza_un_numero_de_serie_repetido(self):
        Equipo.objects.create(denominacion="A", familia=self.familia, numero_serie="X1")
        formulario = EquipoForm(self.datos(numero_serie="X1"))
        self.assertIn("numero_serie", formulario.errors)

    def test_ofrece_las_familias_activas_y_la_que_ya_tiene(self):
        equipo = Equipo.objects.create(denominacion="A", familia=self.familia)
        self.familia.activa = False
        self.familia.save()
        self.assertNotIn(self.familia, EquipoForm().fields["familia"].queryset)
        self.assertIn(
            self.familia, EquipoForm(instance=equipo).fields["familia"].queryset
        )


class ListaDeEquiposTests(TestCase):
    def setUp(self):
        familia = TipoEquipo.objects.get(nombre="Tractor")
        Equipo.objects.create(denominacion="Tractor grande", familia=familia)

    def test_los_tres_perfiles_ven_el_inventario(self):
        for perfil in PERFILES:
            with self.subTest(perfil=perfil):
                usuario = Usuario.objects.create_user(
                    username=f"u-{perfil}", password="Clave-123"
                )
                usuario.groups.add(Group.objects.get(name=perfil))
                self.client.force_login(usuario)
                respuesta = self.client.get(reverse("equipos"))
                self.assertContains(respuesta, "Tractor grande")

    def test_sin_perfil_no_se_ve_el_inventario(self):
        usuario = Usuario.objects.create_user(username="nadie", password="Clave-123")
        self.client.force_login(usuario)
        self.assertEqual(self.client.get(reverse("equipos")).status_code, 403)

    def test_el_estado_se_muestra_con_texto_y_color(self):
        familia = TipoEquipo.objects.get(nombre="Tractor")
        Equipo.objects.create(
            denominacion="Cosechadora",
            familia=familia,
            estado=Equipo.Estado.EN_REPARACION,
        )
        Equipo.objects.create(
            denominacion="Arado",
            familia=familia,
            estado=Equipo.Estado.BAJA,
            fecha_baja=date(2026, 12, 1),
        )
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=OPERARIO))
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("equipos"), {"estado": "todos"})
        casos = [
            ("text-bg-success", "Activo"),
            ("text-bg-warning", "En reparación"),
            ("text-bg-secondary", "De baja"),
        ]
        for clase, texto in casos:
            with self.subTest(texto=texto):
                self.assertContains(
                    respuesta,
                    f'<span class="badge {clase} fs-6">{texto}</span>',
                    html=True,
                )


class AltaDeEquiposTests(TestCase):
    def setUp(self):
        self.familia = TipoEquipo.objects.get(nombre="Apero de labranza")

    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)
        return usuario

    def datos(self):
        return {
            "denominacion": "Arado de cuatro vertederas",
            "familia": self.familia.pk,
        }

    def test_el_gerente_da_de_alta_y_aparece_en_el_inventario(self):
        gerente = self.entrar_como(GERENTE)
        respuesta = self.client.post(reverse("equipo_alta"), self.datos(), follow=True)
        self.assertRedirects(respuesta, reverse("equipos"))
        self.assertContains(respuesta, "Arado de cuatro vertederas")
        self.assertEqual(Equipo.objects.get().creado_por, gerente)

    def test_quien_no_es_gerente_no_puede_dar_de_alta(self):
        self.entrar_como(MECANICO)
        respuesta = self.client.post(reverse("equipo_alta"), self.datos())
        self.assertEqual(respuesta.status_code, 403)
        self.assertFalse(Equipo.objects.exists())

    def test_el_navegador_puede_validar_los_obligatorios(self):
        self.entrar_como(GERENTE)
        respuesta = self.client.get(reverse("equipo_alta"))
        self.assertContains(respuesta, "required")
        self.assertNotContains(respuesta, "novalidate")

    def test_solo_el_gerente_ve_el_boton_de_alta(self):
        self.entrar_como(MECANICO)
        respuesta = self.client.get(reverse("equipos"))
        self.assertNotContains(respuesta, reverse("equipo_alta"))


class FichaDeEquipoTests(TestCase):
    def setUp(self):
        familia = TipoEquipo.objects.get(nombre="Tractor")
        self.equipo = Equipo.objects.create(
            denominacion="Tractor grande", familia=familia, marca="John Deere"
        )
        self.url = reverse("equipo_ficha", args=[self.equipo.pk])

    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(
            username=f"u-{perfil}", password="Clave-123"
        )
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def test_los_tres_perfiles_ven_la_ficha(self):
        for perfil in PERFILES:
            with self.subTest(perfil=perfil):
                self.entrar_como(perfil)
                self.assertContains(self.client.get(self.url), "John Deere")

    def test_el_listado_enlaza_con_la_ficha(self):
        self.entrar_como(MECANICO)
        self.assertContains(self.client.get(reverse("equipos")), self.url)

    def test_un_equipo_que_no_existe_da_404(self):
        self.entrar_como(MECANICO)
        respuesta = self.client.get(reverse("equipo_ficha", args=[9999]))
        self.assertEqual(respuesta.status_code, 404)

    def test_el_estado_se_muestra_con_texto_y_color(self):
        casos = [
            (Equipo.Estado.ACTIVO, "Activo", "text-bg-success"),
            (Equipo.Estado.EN_REPARACION, "En reparación", "text-bg-warning"),
            (Equipo.Estado.BAJA, "De baja", "text-bg-secondary"),
        ]
        self.entrar_como(MECANICO)
        for estado, texto, clase in casos:
            with self.subTest(estado=estado):
                self.equipo.estado = estado
                if estado == Equipo.Estado.BAJA:
                    self.equipo.fecha_baja = date(2026, 12, 1)
                self.equipo.save()
                respuesta = self.client.get(self.url)
                self.assertContains(
                    respuesta,
                    f'<span class="badge {clase} fs-6">{texto}</span>',
                    html=True,
                )

    def test_los_tres_perfiles_pueden_volver_al_listado(self):
        enlace = f'href="{reverse("equipos")}" class="btn btn-outline-secondary'
        for perfil in PERFILES:
            with self.subTest(perfil=perfil):
                self.entrar_como(perfil)
                self.assertContains(self.client.get(self.url), enlace)


class EdicionDeEquiposTests(TestCase):
    def setUp(self):
        self.familia = TipoEquipo.objects.get(nombre="Tractor")
        self.equipo = Equipo.objects.create(
            denominacion="Tractor grande", familia=self.familia, numero_serie="X1"
        )
        self.url = reverse("equipo_edicion", args=[self.equipo.pk])
        self.ficha = reverse("equipo_ficha", args=[self.equipo.pk])

    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def datos(self):
        return {
            "denominacion": "Tractor de la viña",
            "familia": self.familia.pk,
            "numero_serie": "X1",
        }

    def test_el_gerente_edita_conservando_su_numero_de_serie(self):
        self.entrar_como(GERENTE)
        respuesta = self.client.post(self.url, self.datos())
        self.assertRedirects(respuesta, self.ficha)
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.denominacion, "Tractor de la viña")

    def test_quien_no_es_gerente_no_puede_editar(self):
        self.entrar_como(MECANICO)
        respuesta = self.client.post(self.url, self.datos())
        self.assertEqual(respuesta.status_code, 403)
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.denominacion, "Tractor grande")

    def test_solo_el_gerente_ve_el_boton_de_editar(self):
        self.entrar_como(MECANICO)
        self.assertNotContains(self.client.get(self.ficha), self.url)


class ObservacionesDeEquipoTests(TestCase):
    def setUp(self):
        familia = TipoEquipo.objects.get(nombre="Tractor")
        self.equipo = Equipo.objects.create(
            denominacion="Tractor grande", familia=familia
        )
        self.url = reverse("equipo_observaciones", args=[self.equipo.pk])

    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def test_el_mecanico_solo_cambia_las_observaciones(self):
        self.entrar_como(MECANICO)
        self.client.post(
            self.url,
            {"observaciones": "Usar el tapón del cajón 3", "denominación": "Otro"},
        )
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.observaciones, "Usar el tapón del cajón 3")
        self.assertEqual(self.equipo.denominacion, "Tractor grande")

    def test_el_operario_no_puede_cambiarlas(self):
        self.entrar_como(OPERARIO)
        respuesta = self.client.post(self.url, {"observaciones": "Cambio"})
        self.assertEqual(respuesta.status_code, 403)
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.observaciones, "")


class BajaDeEquiposTests(TestCase):
    def setUp(self):
        familia = TipoEquipo.objects.get(nombre="Tractor")
        self.equipo = Equipo.objects.create(
            denominacion="Tractor viejo", familia=familia
        )
        self.url = reverse("equipo_baja", args=[self.equipo.pk])

    def entrar_como(self, perfil):
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=perfil))
        self.client.force_login(usuario)

    def test_la_confirmacion_no_da_de_baja(self):
        self.entrar_como(GERENTE)
        self.assertContains(self.client.get(self.url), "Tractor viejo")
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.estado, Equipo.Estado.ACTIVO)

    def test_el_gerente_da_de_baja_sin_borrar(self):
        self.entrar_como(GERENTE)
        respuesta = self.client.post(self.url)
        self.assertRedirects(respuesta, reverse("equipo_ficha", args=[self.equipo.pk]))
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.estado, Equipo.Estado.BAJA)
        self.assertEqual(self.equipo.fecha_baja, timezone.localdate())

    def test_los_demas_perfiles_no_pueden(self):
        self.entrar_como(MECANICO)
        self.assertEqual(self.client.post(self.url).status_code, 403)
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.estado, Equipo.Estado.ACTIVO)

    def test_no_se_repite_la_baja(self):
        self.entrar_como(GERENTE)
        self.client.post(self.url)
        self.assertEqual(self.client.post(self.url).status_code, 404)

    def test_el_gerente_reactiva_un_equipo(self):
        self.entrar_como(GERENTE)
        self.client.post(self.url)
        self.client.post(reverse("equipo_reactivar", args=[self.equipo.pk]))
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.estado, Equipo.Estado.ACTIVO)
        self.assertIsNone(self.equipo.fecha_baja)

    def test_el_mecanico_no_puede_reactivar(self):
        self.equipo.estado = Equipo.Estado.BAJA
        self.equipo.fecha_baja = date(2026, 12, 1)
        self.equipo.save()
        self.entrar_como(MECANICO)
        url = reverse("equipo_reactivar", args=[self.equipo.pk])
        self.assertEqual(self.client.post(url).status_code, 403)
        self.equipo.refresh_from_db()
        self.assertEqual(self.equipo.estado, Equipo.Estado.BAJA)


class FiltrosDeEquiposTests(TestCase):
    def setUp(self):
        tractor = TipoEquipo.objects.get(nombre="Tractor")
        self.remolque = TipoEquipo.objects.get(nombre="Remolque")
        Equipo.objects.create(denominacion="Tractor de la viña", familia=tractor)
        Equipo.objects.create(denominacion="Basculante", familia=self.remolque)
        usuario = Usuario.objects.create_user(username="ana", password="Clave-123")
        usuario.groups.add(Group.objects.get(name=OPERARIO))
        self.client.force_login(usuario)

    def listar(self, **filtros):
        respuesta = self.client.get(reverse("equipos"), filtros)
        return [equipo.denominacion for equipo in respuesta.context["equipos"]]

    def test_busca_por_parte_de_nombre_sin_distinguir_mayusculas(self):
        self.assertEqual(self.listar(nombre="VIÑA"), ["Tractor de la viña"])

    def test_filtra_por_familia(self):
        self.assertEqual(self.listar(familia=self.remolque.pk), ["Basculante"])

    def test_los_filtros_se_combinan(self):
        self.assertEqual(self.listar(nombre="viña", familia=self.remolque.pk), [])

    def test_busca_tambien_por_marca_y_modelo(self):
        Equipo.objects.create(
            denominacion="Tractor grande",
            familia=TipoEquipo.objects.get(nombre="Tractor"),
            marca="John Deere",
            modelo="6400",
        )
        for texto in ("john", "6400"):
            with self.subTest(texto=texto):
                self.assertEqual(self.listar(nombre=texto), ["Tractor grande"])

    def test_filtra_por_estado_y_oculta_las_bajas_por_defecto(self):
        Equipo.objects.create(
            denominacion="Arado",
            familia=self.remolque,
            estado=Equipo.Estado.BAJA,
            fecha_baja=date(2026, 12, 1),
        )
        Equipo.objects.create(
            denominacion="Cisterna",
            familia=self.remolque,
            estado=Equipo.Estado.EN_REPARACION,
        )
        en_uso = ["Basculante", "Cisterna", "Tractor de la viña"]
        casos = [
            ("", en_uso),
            ("activo", ["Basculante", "Tractor de la viña"]),
            ("en_reparacion", ["Cisterna"]),
            ("baja", ["Arado"]),
            ("todos", ["Arado", *en_uso]),
        ]
        for estado, esperados in casos:
            with self.subTest(estado=estado):
                self.assertEqual(self.listar(estado=estado), esperados)

    def test_pagina_de_diez_en_diez_conservando_los_filtros(self):
        for numero in range(12):
            Equipo.objects.create(
                denominacion=f"Remolque {numero:02}", familia=self.remolque
            )
        primera = self.client.get(reverse("equipos"), {"nombre": "Remolque"})
        self.assertEqual(len(primera.context["equipos"]), 10)
        self.assertContains(primera, 'href="?nombre=Remolque&amp;page=2"')
        self.assertEqual(
            self.listar(nombre="Remolque", page=2), ["Remolque 10", "Remolque 11"]
        )

    def test_hay_tarjetas_para_el_movil_y_tabla_para_el_ordenador(self):
        respuesta = self.client.get(reverse("equipos"))
        self.assertContains(respuesta, 'class="d-md-none"')
        self.assertContains(respuesta, 'class="table-responsive d-none d-md-block"')
        enlace = reverse("equipo_ficha", args=[self.remolque.equipos.get().pk])
        self.assertContains(respuesta, f'href="{enlace}"', count=2)
