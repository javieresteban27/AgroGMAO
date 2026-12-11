from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """
    Usuario de AgroGMAO.

    El perfil (operario, mecánico, gerente) no es un campo: sale de los
    grupos de Django (US-02). Se define un modelo propio ahora porque cambiarlo
    más adelante obligaría a rehacer la base de datos.
    """

    contrasena_temporal = models.BooleanField(
        default=False,
        help_text="La puso el gerente y debe cambiarse en el primer acceso.",
    )
