from django import template

from cuentas.permisos import tiene_perfil

register = template.Library()


@register.filter
def con_perfil(usuario, perfiles):
    """
    Uso: {% if user|con_perfil:"Gerente" %}. Varios perfiles, separados por comas.
    """
    return tiene_perfil(usuario, *perfiles.split(","))
