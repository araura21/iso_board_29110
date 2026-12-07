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
        # El acceso al panel de administración lo da el rol, no una casilla aparte (RN-04, HU-22).
        self.is_staff = self.rol == Rol.ADMINISTRADOR.value
        super().save(*args, **kwargs)

    # El panel de Django pregunta por permisos por modelo; aquí responde la matriz de RN-04:
    # el administrador activo administra todo y los demás roles nada. No se usan grupos ni
    # permisos sueltos de Django.
    def has_perm(self, perm, obj=None) -> bool:
        return self.puede(Accion.ADMINISTRAR)

    def has_module_perms(self, app_label) -> bool:
        return self.puede(Accion.ADMINISTRAR)

    def puede(self, accion: Accion) -> bool:
        return self.is_active and puede(self.rol, accion)

    @property
    def nombre_visible(self) -> str:
        return self.get_full_name() or self.username
