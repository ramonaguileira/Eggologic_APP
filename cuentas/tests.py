import os
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Usuario


CLAVE = "clave-de-prueba-123"


def crear_usuario(rol, **extra):
    return Usuario.objects.create_user(username=rol, password=CLAVE, rol=rol, **extra)


class RolesTests(TestCase):
    def permisos(self, usuario):
        return {
            "retirar": usuario.puede_retirar(),
            "clasificar": usuario.puede_clasificar(),
            "granja": usuario.puede_cargar_granja(),
            "ver_datos": usuario.puede_ver_datos(),
        }

    def test_cada_persona_de_campo_hace_solo_lo_suyo(self):
        todo_no = {"retirar": False, "clasificar": False, "granja": False, "ver_datos": False}
        self.assertEqual(self.permisos(crear_usuario(Usuario.Rol.CHOFER)), {**todo_no, "retirar": True})
        self.assertEqual(self.permisos(crear_usuario(Usuario.Rol.PLANTA)), {**todo_no, "clasificar": True})
        self.assertEqual(self.permisos(crear_usuario(Usuario.Rol.GRANJA)), {**todo_no, "granja": True})

    def test_operador_hace_todo_el_campo(self):
        operador = crear_usuario(Usuario.Rol.OPERADOR)
        self.assertEqual(self.permisos(operador), {"retirar": True, "clasificar": True, "granja": True, "ver_datos": True})

    def test_carbosur_solo_ve_datos(self):
        carbosur = crear_usuario(Usuario.Rol.CARBOSUR)
        self.assertEqual(self.permisos(carbosur), {"retirar": False, "clasificar": False, "granja": False, "ver_datos": True})

    def test_cliente_no_ve_datos_de_campo(self):
        cliente = crear_usuario(Usuario.Rol.CLIENTE)
        self.assertFalse(any(self.permisos(cliente).values()))

    def test_superusuario_es_admin_aunque_no_tenga_rol_admin(self):
        jefe = Usuario.objects.create_superuser(username="jefe", password="clave-de-prueba-123")
        self.assertTrue(jefe.es_admin())
        self.assertTrue(all(self.permisos(jefe).values()))


class InicioTests(TestCase):
    def test_sin_login_va_a_ingresar(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertRedirects(respuesta, reverse("login") + "?next=/")

    def test_operador_va_al_panel(self):
        self.client.force_login(crear_usuario(Usuario.Rol.OPERADOR))
        respuesta = self.client.get(reverse("inicio"))
        self.assertRedirects(respuesta, reverse("captura:panel"))

    def test_cada_persona_de_campo_va_a_su_pantalla(self):
        destinos = {
            Usuario.Rol.CHOFER: "captura:retiro_nuevo",
            Usuario.Rol.PLANTA: "captura:retiros",
            Usuario.Rol.GRANJA: "captura:granja",
        }
        for rol, destino in destinos.items():
            self.client.force_login(crear_usuario(rol))
            self.assertRedirects(self.client.get(reverse("inicio")), reverse(destino), fetch_redirect_response=False)

    def test_cliente_va_a_su_impacto(self):
        self.client.force_login(crear_usuario(Usuario.Rol.CLIENTE))
        respuesta = self.client.get(reverse("inicio"))
        self.assertRedirects(respuesta, reverse("impacto:mi_impacto"))


class RegistroTests(TestCase):
    def test_un_cliente_se_registra_y_queda_logueado(self):
        # El alta pide solo nombre, email y contraseña; la dirección se pide en el primer pedido.
        respuesta = self.client.post(
            reverse("registrarse"),
            {
                "first_name": "Lucía",
                "email": "lucia@example.com",
                "password1": "una-clave-bastante-larga",
                "password2": "una-clave-bastante-larga",
            },
        )
        self.assertRedirects(respuesta, reverse("impacto:mi_impacto"))
        usuario = Usuario.objects.get(username="lucia@example.com")
        self.assertEqual(usuario.rol, Usuario.Rol.CLIENTE)
        self.assertEqual(usuario.cliente.direccion, "")
        self.assertEqual(int(self.client.session["_auth_user_id"]), usuario.pk)

    def test_dos_usuarios_con_el_mismo_email_no_rompen_el_login(self):
        for nombre, clave in [("uno", "clave-del-primero-123"), ("dos", "clave-del-segundo-123")]:
            Usuario.objects.create_user(username=nombre, email="igual@example.com", password=clave)
        respuesta = self.client.post(
            reverse("login"), {"username": "igual@example.com", "password": "clave-del-segundo-123"}
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(
            int(self.client.session["_auth_user_id"]), Usuario.objects.get(username="dos").pk
        )
        # El usuario es el email. La dirección se pide recién en el primer pedido.
        usuario = Usuario.objects.get(username="lucia@example.com")
        self.assertEqual(usuario.rol, Usuario.Rol.CLIENTE)
        self.assertEqual(usuario.cliente.direccion, "")
        self.assertEqual(int(self.client.session["_auth_user_id"]), usuario.pk)

    def test_no_se_registra_dos_veces_el_mismo_email(self):
        crear_usuario(Usuario.Rol.CLIENTE, email="lucia@example.com")
        datos = {"first_name": "Lucía", "email": "Lucia@example.com", "password1": CLAVE, "password2": CLAVE}
        respuesta = self.client.post(reverse("registrarse"), datos)
        self.assertContains(respuesta, "Ya existe una cuenta con este email.")


class LoginTests(TestCase):
    def test_se_entra_con_el_email(self):
        usuario = crear_usuario(Usuario.Rol.CLIENTE, email="lucia@example.com")
        self.client.post(reverse("login"), {"username": "LUCIA@example.com", "password": CLAVE})
        self.assertEqual(int(self.client.session["_auth_user_id"]), usuario.pk)

    def test_dos_usuarios_con_el_mismo_email_no_rompen_el_login(self):
        crear_usuario(Usuario.Rol.ADMIN, email="info@example.com")
        segundo = Usuario.objects.create_user(username="segundo", password="otra-clave-larga-456", email="info@example.com")
        self.client.post(reverse("login"), {"username": "info@example.com", "password": "otra-clave-larga-456"})
        self.assertEqual(int(self.client.session["_auth_user_id"]), segundo.pk)
        self.client.logout()
        respuesta = self.client.post(reverse("login"), {"username": "info@example.com", "password": "incorrecta"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


class PrimeraEntregaTests(TestCase):
    def test_quien_no_es_cliente_vuelve_a_su_inicio(self):
        self.client.force_login(crear_usuario(Usuario.Rol.CHOFER))
        self.assertRedirects(self.client.get(reverse("primera_entrega")), reverse("inicio"), fetch_redirect_response=False)


class PermisosTests(TestCase):
    def test_cliente_no_entra_al_panel(self):
        self.client.force_login(crear_usuario(Usuario.Rol.CLIENTE))
        self.assertEqual(self.client.get(reverse("captura:panel")).status_code, 403)

    def test_carbosur_no_puede_cargar_retiros(self):
        self.client.force_login(crear_usuario(Usuario.Rol.CARBOSUR))
        self.assertEqual(self.client.get(reverse("captura:retiro_nuevo")).status_code, 403)


class PaginasLegalesTests(TestCase):
    def test_privacidad_y_terminos_se_ven_sin_estar_logueado(self):
        self.assertEqual(self.client.get(reverse("privacidad")).status_code, 200)
        self.assertEqual(self.client.get(reverse("terminos")).status_code, 200)

    def test_estan_enlazadas_desde_el_pie_de_pagina(self):
        respuesta = self.client.get(reverse("login"))
        self.assertContains(respuesta, reverse("privacidad"))
        self.assertContains(respuesta, reverse("terminos"))


class CrearAdminTests(TestCase):
    def test_crea_el_admin_una_sola_vez_y_solo_con_las_variables(self):
        with patch.dict(os.environ, {"DJANGO_SUPERUSER_EMAIL": "", "DJANGO_SUPERUSER_PASSWORD": ""}):
            call_command("crear_admin", stdout=StringIO())
        self.assertFalse(Usuario.objects.exists())
        # El comando usa el email como nombre de usuario (cambio del 14/10).
        variables = {"DJANGO_SUPERUSER_EMAIL": "admin@example.com", "DJANGO_SUPERUSER_PASSWORD": "clave-larga-de-prueba-123"}
        with patch.dict(os.environ, variables):
            call_command("crear_admin", stdout=StringIO())
            call_command("crear_admin", stdout=StringIO())
        admin = Usuario.objects.get()
        self.assertTrue(admin.is_superuser and admin.es_admin())
        self.assertTrue(admin.check_password("clave-larga-de-prueba-123"))
