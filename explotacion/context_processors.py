from . import parametros


def explotacion(request):
    """Deja el nombre de la explotación disponible en todas las plantillas."""
    return {"nombre_explotacion": parametros.leer(parametros.NOMBRE)}
