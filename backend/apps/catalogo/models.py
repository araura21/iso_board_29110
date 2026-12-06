"""Catálogo de familias, normas, apartados e ítems (M1, M2, M3).

Todo el contenido es dato: ningún código de la ISO/IEC 29110 está fijo en el
código, de modo que otra familia (ISO 9001, ISO/IEC 25010...) se registra sin
cambiar el programa.
"""
from django.db import models


class Familia(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class TipoDocumento(models.Model):
    """Catálogo de tipos de documento de una familia (visión general, perfiles, guías...)."""

    familia = models.ForeignKey(Familia, on_delete=models.CASCADE, related_name="tipos_documento")
    clave = models.SlugField(max_length=60)
    nombre = models.CharField(max_length=120)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["familia", "orden", "nombre"]
        constraints = [models.UniqueConstraint(fields=["familia", "clave"], name="tipo_documento_unico_por_familia")]

    def __str__(self):
        return self.nombre


class Perfil(models.Model):
    """Catálogo de perfiles de una familia (Entrada, Básico, Intermedio, Avanzado...)."""

    familia = models.ForeignKey(Familia, on_delete=models.CASCADE, related_name="perfiles")
    nombre = models.CharField(max_length=80)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["familia", "orden", "nombre"]
        constraints = [models.UniqueConstraint(fields=["familia", "nombre"], name="perfil_unico_por_familia")]

    def __str__(self):
        return self.nombre


class Norma(models.Model):
    class TipoAcceso(models.TextChoices):
        GRATUITO = "gratuito", "Gratuito"
        PAGO = "pago", "De pago"
        INSTITUCIONAL = "institucional", "Institucional"

    familia = models.ForeignKey(Familia, on_delete=models.PROTECT, related_name="normas")
    codigo = models.CharField(max_length=40)
    titulo = models.CharField(max_length=200)
    edicion = models.CharField(max_length=60, blank=True)
    tipo = models.ForeignKey(TipoDocumento, on_delete=models.PROTECT, null=True, blank=True, related_name="normas")
    audiencia = models.TextField(blank=True)
    introduccion = models.TextField(blank=True)
    enlace_oficial = models.URLField(blank=True)
    tipo_acceso = models.CharField(max_length=20, choices=TipoAcceso.choices, blank=True)
    proposito = models.TextField(blank=True)
    contenido_principal = models.TextField(blank=True)
    perfiles = models.ManyToManyField(Perfil, blank=True, related_name="normas")
    normas_vinculadas = models.ManyToManyField("self", blank=True)
    fuentes = models.TextField(blank=True)
    enlace_verificado_el = models.DateField(null=True, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["familia", "codigo"]
        constraints = [models.UniqueConstraint(fields=["familia", "codigo"], name="norma_unica_por_familia")]

    def __str__(self):
        return f"{self.codigo} {self.titulo}"


class Apartado(models.Model):
    """Sección de una norma. Con `padre` forma la jerarquía proceso → actividad → tarea."""

    class Tipo(models.TextChoices):
        PROCESO = "proceso", "Proceso"
        ACTIVIDAD = "actividad", "Actividad"
        SECCION = "seccion", "Sección"

    norma = models.ForeignKey(Norma, on_delete=models.PROTECT, related_name="apartados")
    padre = models.ForeignKey("self", on_delete=models.PROTECT, null=True, blank=True, related_name="hijos")
    tipo = models.CharField(max_length=20, choices=Tipo.choices, default=Tipo.SECCION)
    codigo = models.CharField(max_length=40)
    nombre = models.CharField(max_length=200)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["norma", "orden", "codigo"]
        constraints = [models.UniqueConstraint(fields=["norma", "codigo"], name="apartado_unico_por_norma")]

    def __str__(self):
        return f"{self.codigo} {self.nombre}"


class Item(models.Model):
    """Ítem de verificación. Se desactiva en lugar de borrarse para no romper el historial."""

    apartado = models.ForeignKey(Apartado, on_delete=models.PROTECT, related_name="items")
    codigo = models.CharField(max_length=40)
    enunciado = models.TextField()
    producto_esperado = models.TextField(blank=True)
    rol_responsable = models.CharField(max_length=120, blank=True)
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "ítem de verificación"
        verbose_name_plural = "ítems de verificación"
        ordering = ["apartado", "orden", "codigo"]

    def __str__(self):
        return self.codigo
