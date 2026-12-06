"""Verificación de permisos en el servidor para las vistas (RN-04, RNF-03)."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .permisos import Accion


def requiere_permiso(accion: Accion):
    """Exige sesión iniciada y que el rol del usuario permita la acción; si no, responde 403."""

    def decorador(vista):
        @login_required
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not request.user.puede(accion):
                raise PermissionDenied
            return vista(request, *args, **kwargs)

        return envoltura

    return decorador
