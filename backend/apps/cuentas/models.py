"""Usuario del sistema con su rol (entidad Usuario del modelo de datos)."""
from django.contrib.auth.models import AbstractUser
from django.db import models

from .permisos import Accion, Rol, puede


class Usuario(AbstractUser):
    """Usuario de Django ampliado con correo único y rol.

    La contraseña la gestiona Django con hash y sal (RNF-03); nunca se guarda en texto plano.
    """

    ROLES = [(rol.value, rol.etiqueta) for rol in Rol]

    email = models.EmailField("correo", unique=True)
    rol = models.CharField(max_length=20, choices=ROLES, default=Rol.CONSULTOR.value)

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def save(self, *args, **kwargs):
        # Un superusuario creado por consola es siempre administrador del sistema.
        if self.is_superuser:
            self.rol = Rol.ADMINISTRADOR.value
        super().save(*args, **kwargs)

    def puede(self, accion: Accion) -> bool:
        return self.is_active and puede(self.rol, accion)

    @property
    def nombre_visible(self) -> str:
        return self.get_full_name() or self.username
