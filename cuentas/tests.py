from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, AnonymousUser

from django.test import TestCase, Client, override_settings, RequestFactory
from django.urls import reverse, include, path
from django.conf import settings

from django.core.exceptions import PermissionDenied
from django.views import View
from django.http import HttpResponse

from django.contrib.sessions.models import Session
from django.utils import timezone

from .forms import UsuarioAltaForm, UsuarioEdicionForm

from datetime import timedelta

from .permisos import (
    GERENTE,
    MECANICO,
    OPERARIO,
    PerfilRequeridoMixin,
    perfil_requerido,
    tiene_perfil,
)

from .models import Usuario

class UsuarioTests(TestCase):
    def test_django_usa_nuestro_modelo_de_usuario(self):
        self.assertIs(get_user_model(), Usuario)

    def test_nace_activo(self):
        usuario = Usuario.objects.create_user(
            username="luis", password="clave-123"
        )
        self.assertTrue(usuario.is_active)

    def test_la_contrasena_no_es_temporal_por_defecto(self):
        usuario = Usuario.objects.create_user(
            username="luis", password="clave-123"
        )
        self.assertFalse(usuario.contrasena_temporal)

class AutenticacionTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username="luis", password="clave-123"
        )

    def test_la_pantalla_de_entrada_se_muestra(self):
        respuesta = self.client.get(reverse("login"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Entrar")

    def test_entra_con_credenciales_correctas_y_va_al_inicio(self):
        respuesta = self.client.post(
            reverse("login"), {"username": "luis", "password": "clave-123"}
        )
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_credenciales_incorrectas_no_abren_sesion(self):
        respuesta = self.client.post(
            reverse("login"), {"username": "luis", "password": "otra-clave"}
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_salir_cierra_la_sesion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_el_error_es_el_mismo_si_falla_el_usuario_o_la_contrasena(self):
        usuario_inexistente = self.client.post(
            reverse("login"), {"username": "nadie", "password": "clave-123"}
        )
        contrasena_incorrecta = self.client.post(
            reverse("login"), {"username": "luis", "password": "otra-clave"}
        )
        errores_1 = usuario_inexistente.context["form"].non_field_errors()
        errores_2 = contrasena_incorrecta.context["form"].non_field_errors()
        self.assertTrue(errores_1)
        self.assertEqual(errores_1, errores_2)

class BloqueoTests(TestCase):
    def setUp(self):
        Usuario.objects.create_user(username="luis", password="clave-123")

    def fallar(self, veces):
        for _ in range(veces):
            self.client.post(
                reverse("login"), {"username": "luis", "password": "incorrecta"}
            )

    def test_se_bloquea_tras_demasiados_intentos_fallidos(self):
        self.fallar(3)
        respuesta = self.client.post(
            reverse("login"), {"username": "luis", "password": "clave-123"}
        )
        self.assertContains(respuesta, "bloqueado", status_code=429)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_un_acceso_correcto_reinicia_el_contador(self):
        self.fallar(2)
        entrada = self.client.post(
            reverse("login"), {"username": "luis", "password": "clave-123"}
        )
        self.assertEqual(entrada.status_code, 302)
        self.client.post(reverse("logout"))
        self.fallar(2)
        entrada = self.client.post(
            reverse("login"), {"username": "luis", "password": "clave-123"}
        )
        self.assertEqual(entrada.status_code, 302)

    def test_el_bloqueo_no_depende_de_que_el_usuario_exista(self):
        for _ in range(3):
            self.client.post(
                reverse("login"), {"username": "inexistente", "password": "incorrecta"}
            )
        respuesta = self.client.post(
            reverse("login"), {"username": "inexistente", "password": "incorrecta"}
        )
        self.assertContains(respuesta, "bloqueado", status_code=429)

class SeguridadTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username="luis", password="clave-123"
        )

    def test_la_contrasena_se_guarda_con_hash(self):
        self.assertNotIn("clave-123", self.usuario.password)
        self.assertTrue(self.usuario.check_password("clave-123"))

    def test_el_formulario_exige_token_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        respuesta = cliente.post(
            reverse("login"), {"username": "luis", "password": "clave-123"}
        )
        self.assertEqual(respuesta.status_code, 403)

    def test_la_cookie_de_sesion_no_es_accesible_desde_javascript(self):
        self.client.post(
            reverse("login"), {"username": "luis", "password": "clave-123"}
        )
        cookie = self.client.cookies[settings.SESSION_COOKIE_NAME]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")

    def test_el_formulario_esta_pensado_para_el_movil(self):
        respuesta = self.client.get(reverse("login"))
        self.assertContains(respuesta, 'autocomplete="username"')
        self.assertContains(respuesta, 'autocomplete="current-password"')
        self.assertContains(respuesta, "form-control-lg")

class GruposDePerfilTests(TestCase):
    def test_los_tres_grupos_existen_tras_migrar(self):
        nombres = set(Group.objects.values_list("name", flat=True))
        self.assertLessEqual({"Operario", "Mecánico", "Gerente"}, nombres)

class PermisosTests(TestCase):
    def crear_usuario(self, nombre, *grupos, **extra):
        usuario = Usuario.objects.create_user(
            username=nombre, password="clave-123", **extra
        )
        for grupo in grupos:
            usuario.groups.add(Group.objects.get(name=grupo))
        return usuario

    def test_un_perfil_solo_pasa_con_su_grupo(self):
        operario = self.crear_usuario("operario", OPERARIO)
        self.assertTrue(tiene_perfil(operario, OPERARIO))
        self.assertFalse(tiene_perfil(operario, GERENTE))

    def test_cada_perfil_se_distingue_de_los_demas(self):
        for perfil in (OPERARIO, MECANICO, GERENTE):
            usuario = self.crear_usuario(f"u-{perfil}", perfil)
            otros = {OPERARIO, MECANICO, GERENTE} - {perfil}
            self.assertTrue(tiene_perfil(usuario, perfil))
            for otro in otros:
                self.assertFalse(tiene_perfil(usuario, otro))

    def test_un_usuario_con_varios_grupos_suma_sus_permisos(self):
        todoterreno = self.crear_usuario("todo", OPERARIO, MECANICO, GERENTE)
        self.assertTrue(tiene_perfil(todoterreno, GERENTE))
        self.assertTrue(tiene_perfil(todoterreno, MECANICO))
        mecanico_y_operario = self.crear_usuario("dos", OPERARIO, MECANICO)
        self.assertTrue(tiene_perfil(mecanico_y_operario, MECANICO, GERENTE))
        self.assertFalse(tiene_perfil(mecanico_y_operario, GERENTE))

    def test_sin_grupos_no_hay_perfil(self):
        sin_perfil = self.crear_usuario("nadie")
        self.assertFalse(tiene_perfil(sin_perfil, OPERARIO, MECANICO, GERENTE))

    def test_un_anonimo_no_tiene_perfil(self):
        self.assertFalse(tiene_perfil(AnonymousUser(), OPERARIO))

    def test_el_superusuario_pasa_siempre(self):
        admin = Usuario.objects.create_superuser("admin", password="clave-123")
        self.assertTrue(tiene_perfil(admin, GERENTE))

    def test_el_decorador_deja_pasar_o_deniega(self):
        @perfil_requerido(GERENTE)
        def vista(request):
            return HttpResponse("ok")

        fabrica = RequestFactory()
        peticion = fabrica.get("/")
        peticion.user = self.crear_usuario("gerente", GERENTE)
        self.assertEqual(vista(peticion).status_code, 200)

        peticion.user = self.crear_usuario("operario", OPERARIO)
        with self.assertRaises(PermissionDenied):
            vista(peticion)

    def test_el_mixin_deja_pasar_o_deniega(self):
        class VistaDeGerente(PerfilRequeridoMixin, View):
            perfiles = (GERENTE,)

            def get(self, request):
                return HttpResponse("ok")

        fabrica = RequestFactory()
        peticion = fabrica.get("/")
        peticion.user = self.crear_usuario("gerente", GERENTE)
        self.assertEqual(VistaDeGerente.as_view()(peticion).status_code, 200)

        peticion.user = self.crear_usuario("mecanico", MECANICO)
        with self.assertRaises(PermissionDenied):
            VistaDeGerente.as_view()(peticion)

@perfil_requerido(GERENTE)
def vista_de_costes(request):
    return HttpResponse("tabla de costes")

urlpatterns = [
    path("", include("core.urls")),
    path("cuentas/", include("cuentas.urls")),
    path("costes/", vista_de_costes, name="costes"),
    path("equipos/", include("equipos.urls")),
]

@override_settings(ROOT_URLCONF=__name__)
class AccesoDenegadoTests(TestCase):
    def entrar_como(self, nombre, grupo):
        usuario = Usuario.objects.create_user(
            username=nombre, password="clave-123"
        )
        usuario.groups.add(Group.objects.get(name=grupo))
        self.client.force_login(usuario)

    def test_un_operario_ve_el_mensaje_de_permiso_denegado(self):
        self.entrar_como("operario", OPERARIO)
        respuesta = self.client.get("/costes/")
        self.assertContains(
            respuesta, "No tienes permiso para ver esto", status_code=403
        )

    def test_un_gerente_entra(self):
        self.entrar_como("gerente", GERENTE)
        respuesta = self.client.get("/costes/")
        self.assertContains(respuesta, "tabla de costes")

    def test_sin_sesion_se_va_al_inicio_de_sesion(self):
        respuesta = self.client.get("/costes/")
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next=/costes/"
        )

class FormularioDeUsuarioTests(TestCase):
    def pk(self, perfil):
        return Group.objects.get(name=perfil).pk

    def crear(self, nombre, *perfiles, **extra):
        usuario = Usuario.objects.create_user(
            username=nombre,
            password="clave-123",
            first_name=nombre,
            **extra,
        )
        for perfil in perfiles:
            usuario.groups.add(Group.objects.get(name=perfil))
        return usuario

    def datos_alta(self, **cambios):
        datos = {
            "username": "luis",
            "first_name": "Luis",
            "last_name": "González",
            "password": "clave-123",
            "perfiles": [self.pk(OPERARIO)]
        }
        datos.update(cambios)
        return datos

    def datos_edicion(self, usuario, perfiles, activo=True):
        datos = {
            "username": usuario.username,
            "first_name": usuario.first_name,
            "last_name": "",
            "perfiles": [self.pk(perfil) for perfil in perfiles],
        }
        if activo:
            datos["is_active"] = "on"
        return datos

    def nombres_de_grupos(self, usuario):
        return {grupo.name for grupo in usuario.groups.all()}

    def test_el_alta_crea_el_usuario_con_contrasena_temporal(self):
        formulario = UsuarioAltaForm(self.datos_alta())
        self.assertTrue(formulario.is_valid(), formulario.errors)
        usuario = formulario.save()
        self.assertTrue(usuario.check_password("clave-123"))
        self.assertTrue(usuario.contrasena_temporal)
        self.assertTrue(usuario.is_active)
        self.assertEqual(self.nombres_de_grupos(usuario), {OPERARIO})

    def test_el_alta_admite_varios_perfiles(self):
        datos = self.datos_alta(perfiles=[self.pk(OPERARIO), self.pk(MECANICO)])
        formulario = UsuarioAltaForm(datos)
        self.assertTrue(formulario.is_valid(), formulario.errors)
        usuario = formulario.save()
        self.assertEqual(self.nombres_de_grupos(usuario), {OPERARIO, MECANICO})

    def test_el_alta_exige_un_perfil(self):
        formulario = UsuarioAltaForm(self.datos_alta(perfiles=[]))
        self.assertFalse(formulario.is_valid())
        self.assertIn("perfiles", formulario.errors)

    def test_el_alta_rechaza_una_contrasena_debil(self):
        formulario = UsuarioAltaForm(self.datos_alta(password="1234"))
        self.assertFalse(formulario.is_valid())
        self.assertIn("password", formulario.errors)

    def test_el_alta_rechaza_un_usuario_repetido(self):
        self.crear("luis", OPERARIO)
        formulario = UsuarioAltaForm(self.datos_alta())
        self.assertFalse(formulario.is_valid())
        self.assertIn("username", formulario.errors)

    def test_la_edicion_cambia_los_perfiles(self):
        usuario = self.crear("luis", OPERARIO)
        datos = self.datos_edicion(usuario, [OPERARIO, MECANICO])
        formulario = UsuarioEdicionForm(datos, instance=usuario)
        self.assertTrue(formulario.is_valid(), formulario.errors)
        formulario.save()
        self.assertEqual(self.nombres_de_grupos(usuario), {OPERARIO, MECANICO})

    def test_no_se_puede_desactivar_al_ultimo_gerente(self):
        gerente = self.crear("jefe", GERENTE)
        datos = self.datos_edicion(gerente, [GERENTE], activo=False)
        formulario = UsuarioEdicionForm(datos, instance=gerente)
        self.assertFalse(formulario.is_valid())
        self.assertIn("al menos un gerente", str(formulario.non_field_errors()))

    def test_no_se_puede_quitar_el_perfil_al_ultimo_gerente(self):
        gerente = self.crear("jefe", GERENTE)
        datos = self.datos_edicion(gerente, [OPERARIO])
        formulario = UsuarioEdicionForm(datos, instance=gerente)
        self.assertFalse(formulario.is_valid())

    def test_se_puede_desactivar_un_gerente_si_queda_otro(self):
        self.crear("otro", GERENTE)
        gerente = self.crear("jefe", GERENTE)
        datos = self.datos_edicion(gerente, [GERENTE], activo=False)
        formulario = UsuarioEdicionForm(datos, instance=gerente)
        self.assertTrue(formulario.is_valid(), formulario.errors)
        formulario.save()
        gerente.refresh_from_db()
        self.assertFalse(gerente.is_active)

    def test_un_gerente_desactivado_no_cuenta_como_gerente(self):
        self.crear("inactivo", GERENTE, is_active=False)
        gerente = self.crear("jefe", GERENTE)
        datos = self.datos_edicion(gerente, [GERENTE], activo=False)
        formulario = UsuarioEdicionForm(datos, instance=gerente)
        self.assertFalse(formulario.is_valid())

class ListaDeUsuariosTests(TestCase):
    def entrar_como(self, nombre, *grupos, **extra):
        usuario = Usuario.objects.create_user(
            username=nombre,
            password="clave-123",
            first_name=nombre.capitalize(),
            **extra,
        )
        for grupo in grupos:
            usuario.groups.add(Group.objects.get(name=grupo))
        self.client.force_login(usuario)
        return usuario

    def test_un_operario_no_accede(self):
        self.entrar_como("operario", OPERARIO)
        respuesta = self.client.get(reverse("usuarios"))
        self.assertContains(
            respuesta, "No tienes permiso para ver esto", status_code=403
        )

    def test_un_mecanico_no_accede(self):
        self.entrar_como("mecanico", MECANICO)
        respuesta = self.client.get(reverse("usuarios"))
        self.assertContains(
            respuesta, "No tienes permiso para ver esto", status_code=403
        )

    def test_sin_sesion_va_al_inicio_de_sesion(self):
        respuesta = self.client.get(reverse("usuarios"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('usuarios')}"
        )

    def test_el_gerente_ve_los_usuarios_y_su_estado(self):
        self.entrar_como("jefe", GERENTE)
        Usuario.objects.create_user(
            username="baja", password="clave-123", is_active=False
        )
        respuesta = self.client.get(reverse('usuarios'))
        self.assertContains(respuesta, "jefe")
        self.assertContains(respuesta, "Gerente")
        self.assertContains(respuesta, "Desactivado")

    def test_el_menu_muestra_usuarios_solo_al_gerente(self):
        self.entrar_como("operario", OPERARIO)
        respuesta = self.client.get(reverse("inicio"))
        self.assertNotContains(respuesta, reverse("usuarios"))
        self.client.logout()
        self.entrar_como("jefe", GERENTE)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, reverse("usuarios"))

    def test_un_usuario_activo_no_aparece_como_desactivado(self):
        self.entrar_como("jefe", GERENTE)
        respuesta = self.client.get(reverse("usuarios"))
        self.assertContains(respuesta, "Activo")
        self.assertNotContains(respuesta, "Desactivado")

class AltaDeUsuariosTests(TestCase):
    def setUp(self):
        gerente = Usuario.objects.create_user(
            username="jefe", password="clave-123", first_name="Jefe"
        )
        gerente.groups.add(Group.objects.get(name=GERENTE))
        self.client.force_login(gerente)

    def datos(self, **cambios):
        datos = {
            "username": "luis",
            "first_name": "Luis",
            "last_name": "González",
            "password": "clave-123",
            "perfiles": [Group.objects.get(name=OPERARIO).pk],
        }
        datos.update(cambios)
        return datos

    def test_el_formulario_se_muestra(self):
        respuesta = self.client.get(reverse("usuario_alta"))
        self.assertContains(respuesta, "Contraseña inicial")
        self.assertContains(respuesta, "Operario")
        self.assertContains(respuesta, "form-control")

    def test_el_alta_crea_el_usuario_y_vuelve_a_la_lista(self):
        respuesta = self.client.post(
            reverse("usuario_alta"), self.datos(), follow=True
        )
        self.assertRedirects(respuesta, reverse("usuarios"))
        self.assertContains(respuesta, "Usuario creado")
        usuario = Usuario.objects.get(username="luis")
        self.assertTrue(usuario.contrasena_temporal)

    def test_el_alta_con_errores_no_crea_nada(self):
        respuesta = self.client.post(
            reverse("usuario_alta"), self.datos(perfiles=[])
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Elige al menos un perfil.")
        self.assertFalse(Usuario.objects.filter(username="luis").exists())

    def test_un_operario_no_puede_dar_de_alta(self):
        self.client.logout()
        operario = Usuario.objects.create_user(username="juan", password="clave-123")
        operario.groups.add(Group.objects.get(name=OPERARIO))
        self.client.force_login(operario)
        respuesta = self.client.post(reverse("usuario_alta"), self.datos())
        self.assertEqual(respuesta.status_code, 403)
        self.assertFalse(Usuario.objects.filter(username="luis").exists())

class EdicionDeUsuariosTests(TestCase):
    def crear(self, nombre, *grupos, **extra):
        usuario = Usuario.objects.create_user(
            username=nombre,
            password="clave-123",
            first_name=nombre.capitalize(),
            **extra,
        )
        for grupo in grupos:
            usuario.groups.add(Group.objects.get(name=grupo))
        return usuario

    def setUp(self):
        self.gerente = self.crear("jefe", GERENTE)
        self.client.force_login(self.gerente)

    def url(self, usuario):
        return reverse("usuario_edicion", args=[usuario.pk])

    def datos(self, usuario, perfiles, activo=True):
        datos = {
            "username": usuario.username,
            "first_name": usuario.first_name,
            "last_name": "",
            "perfiles": [Group.objects.get(name=p).pk for p in perfiles],
        }
        if activo:
            datos["is_active"] = "on"
        return datos

    def test_el_formulario_muestra_los_perfiles_actuales(self):
        operario = self.crear("juan", OPERARIO)
        respuesta = self.client.post(
            self.url(operario),
            self.datos(operario, [OPERARIO, MECANICO]),
            follow=True,
        )
        self.assertRedirects(respuesta, reverse("usuarios"))
        self.assertContains(respuesta, "Cambios guardados")
        nombres = {grupo.name for grupo in operario.groups.all()}
        self.assertEqual(nombres, {OPERARIO, MECANICO})

    def test_se_cambian_los_perfiles(self):
        operario = self.crear("juan", OPERARIO)
        respuesta = self.client.post(
            self.url(operario),
            self.datos(operario, [OPERARIO, MECANICO]),
            follow=True,
        )
        self.assertRedirects(respuesta, reverse("usuarios"))
        self.assertContains(respuesta, "Cambios guardados")
        nombres = {grupo.name for grupo in operario.groups.all()}
        self.assertEqual(nombres, {OPERARIO, MECANICO})

    def test_se_desactiva_un_usuario_sin_borrarlo(self):
        operario = self.crear("juan", OPERARIO)
        self.client.post(
            self.url(operario), self.datos(operario, [OPERARIO], activo=False)
        )
        operario.refresh_from_db()
        self.assertFalse(operario.is_active)
        self.assertTrue(Usuario.objects.filter(pk=operario.pk).exists())

    def test_no_deja_desactivar_al_unico_gerente(self):
        respuesta = self.client.post(
            self.url(self.gerente),
            self.datos(self.gerente, [GERENTE], activo=False),
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(
            respuesta, "Tiene que quedar al menos un gerente activo."
        )
        self.gerente.refresh_from_db()
        self.assertTrue(self.gerente.is_active)

    def test_la_edicion_exige_un_perfil(self):
        operario = self.crear("juan", OPERARIO)
        respuesta = self.client.post(
            self.url(operario), self.datos(operario, [])
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Elige al menos un perfil.")

    def test_un_operario_no_puede_editar(self):
        operario = self.crear("juan", OPERARIO)
        self.client.force_login(operario)
        respuesta = self.client.post(
            self.url(self.gerente), self.datos(self.gerente, [OPERARIO])
        )
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(
            {grupo.name for grupo in self.gerente.groups.all()}, {GERENTE}
        )

class DesactivacionTests(TestCase):
    def test_un_usuario_desactivado_no_puede_entrar(self):
        Usuario.objects.create_user(
            username="baja", password="clave-123", is_active=False
        )
        respuesta = self.client.post(
            reverse("login"), {"username": "baja", "password": "clave-123"}
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_al_desactivarlo_pierde_la_sesion_que_tuviera_abierta(self):
        usuario = Usuario.objects.create_user(username="juan", password="clave-123")
        self.client.force_login(usuario)
        usuario.is_active = False
        usuario.save()
        respuesta = self.client.get(reverse("inicio"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('inicio')}"
        )

    def test_no_hay_forma_de_borrar_un_usuario_desde_la_aplicacion(self):
        gerente = Usuario.objects.create_user(username="jefe", password="clave-123")
        gerente.groups.add(Group.objects.get(name=GERENTE))
        self.client.force_login(gerente)
        otro = Usuario.objects.create_user(username="juan", password="clave-123")
        respuesta = self.client.delete(reverse("usuario_edicion", args=[otro.pk]))
        self.assertEqual(respuesta.status_code, 405)
        self.assertTrue(Usuario.objects.filter(pk=otro.pk).exists())

class BotonSalirTests(TestCase):
    def test_el_boton_de_salir_esta_siempre_visible(self):
        usuario = Usuario.objects.create_user(username="luis", password="clave-123")
        self.client.force_login(usuario)
        html = self.client.get(reverse("inicio")).content.decode()
        self.assertIn(reverse("logout"), html)
        self.assertLess(
            html.index(reverse("logout")), html.index('id="menu-principal"')
        )

class SesionTests(TestCase):
    def setUp(self):
        usuario = Usuario.objects.create_user(username="luis", password="clave-123")
        self.client.force_login(usuario)

    def test_cada_peticion_renueva_la_caducidad(self):
        Session.objects.update(expire_date=timezone.now() + timedelta(minutes=1))
        self.client.get(reverse("inicio"))
        restante = Session.objects.get().expire_date - timezone.now()
        self.assertGreater(
            restante, timedelta(seconds=settings.SESSION_COOKIE_AGE - 60)
        )

    def test_una_sesion_caducada_pide_entrar_de_nuevo(self):
        Session.objects.update(expire_date=timezone.now() - timedelta(minutes=1))
        respuesta = self.client.get(reverse("inicio"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('inicio')}"
        )

    def test_la_duracion_es_razonable_para_el_movil_de_campo(self):
        self.assertGreaterEqual(settings.SESSION_COOKIE_AGE, 30 * 60)
        self.assertLessEqual(settings.SESSION_COOKIE_AGE, 12 * 3600)

class CambioDeContrasenaTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username="luis", password="clave-123", contrasena_temporal=True
        )
        self.client.force_login(self.usuario)

    def cambiar(self, actual, nueva):
        return self.client.post(
            reverse("cambiar_contrasena"),
            {"old_password": actual, "new_password1": nueva, "new_password2": nueva},
        )

    def test_cambia_la_contrasena_y_quita_la_marca_de_temporal(self):
        respuesta = self.cambiar("clave-123", "tractor-verde-42")
        self.assertRedirects(respuesta, reverse("inicio"))
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password("tractor-verde-42"))
        self.assertFalse(self.usuario.contrasena_temporal)

    def test_rechaza_una_contrasena_no_valida(self):
        casos = [
            ("incorrecta", "tractor-verde-42"), # actual equivocada
            ("clave-123", "abc12"), # demasiado corta
            ("clave-123", "clave-123"), # igual que la actual
        ]
        for actual, nueva in casos:
            with self.subTest(actual=actual, nueva=nueva):
                self.assertEqual(self.cambiar(actual, nueva).status_code, 200)
                self.usuario.refresh_from_db()
                self.assertTrue(self.usuario.check_password("clave-123"))
                self.assertTrue(self.usuario.contrasena_temporal)

class ContrasenaTemporalTests(TestCase):
    def entrar(self, temporal):
        usuario = Usuario.objects.create_user(
            username="luis", password="clave-123", contrasena_temporal=temporal
        )
        self.client.force_login(usuario)

    def test_con_temporal_cualquier_pantalla_lleva_a_cambiarla(self):
        self.entrar(temporal=True)
        respuesta = self.client.get(reverse("inicio"))
        self.assertRedirects(respuesta, reverse("cambiar_contrasena"))

    def test_con_temporal_se_puede_salir(self):
        self.entrar(temporal=True)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("login"))

    def test_sin_temporal_se_navega_con_normalidad(self):
        self.entrar(temporal=False)
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)

    def test_tras_cambiarla_se_puede_navegar(self):
        self.entrar(temporal=True)
        self.client.post(
            reverse("cambiar_contrasena"),
            {
                "old_password": "clave-123",
                "new_password1": "tractor-verde-42",
                "new_password2": "tractor-verde-42",
            },
        )
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)

class RestablecerContrasenaTests(TestCase):
    def setUp(self):
        self.gerente = Usuario.objects.create_user(username="jefe", password="Clave-123")
        self.gerente.groups.add(Group.objects.get(name=GERENTE))
        self.otro = Usuario.objects.create_user(username="juan", password="Clave-123")
        self.client.force_login(self.gerente)

    def restablecer(self, usuario):
        return self.client.post(
            reverse("usuario_contrasena", args=[usuario.pk]),
            {"new_password1": "temporal-campo-7", "new_password2": "temporal-campo-7"},
        )

    def test_el_gerente_asigna_una_temporal(self):
        respuesta = self.restablecer(self.otro)
        self.assertRedirects(respuesta, reverse("usuarios"))
        self.otro.refresh_from_db()
        self.assertTrue(self.otro.check_password("temporal-campo-7"))
        self.assertTrue(self.otro.contrasena_temporal)

    def test_quien_no_es_gerente_no_puede(self):
        self.client.force_login(self.otro)
        respuesta = self.restablecer(self.gerente)
        self.assertEqual(respuesta.status_code, 403)
        self.gerente.refresh_from_db()
        self.assertTrue(self.gerente.check_password("Clave-123"))

    def test_no_puede_restablecer_la_suya(self):
        self.assertEqual(self.restablecer(self.gerente).status_code, 404)

    def test_no_puede_restablecer_la_de_un_superusuario(self):
        admin = Usuario.objects.create_superuser("admin", password="Clave-123")
        self.assertEqual(self.restablecer(admin).status_code, 404)

    def test_el_usuario_pierde_la_sesion_abierta(self):
        movil = Client()
        movil.force_login(self.otro)
        self.restablecer(self.otro)
        respuesta = movil.get(reverse("inicio"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('inicio')}"
        )

    def test_la_pantalla_muestra_de_quien_es_la_contrasena(self):
        respuesta = self.client.get(
            reverse("usuario_contrasena", args=[self.otro.pk])
        )
        self.assertContains(respuesta, "Contraseña temporal para")
        self.assertContains(respuesta, "juan")

    def test_la_lista_no_ofrece_restablecer_la_propia(self):
        respuesta = self.client.get(reverse("usuarios"))
        self.assertContains(
            respuesta, reverse("usuario_contrasena", args=[self.otro.pk])
        )
        self.assertNotContains(respuesta, reverse("usuario_contrasena", args=[self.gerente.pk]))