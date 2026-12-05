"""Organizaciones, evaluaciones, respuestas y evidencias (M4, M5).

Los campos `porcentaje` y `estado` de Evaluacion son una copia del cálculo para
listados e historial; la regla vive en `servicios/` y se recalcula al cambiar
una respuesta o una evidencia (ver `signals.py`).
"""
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from apps.catalogo.models import Item, Norma, Perfil

from .servicios.dominio import Estado, Valor


class Organizacion(models.Model):
    nombre = models.CharField(max_length=200)
    numero_personas = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    perfil_objetivo = models.ForeignKey(Perfil, on_delete=models.PROTECT, related_name="organizaciones")
    creada_el = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "organización"
        verbose_name_plural = "organizaciones"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Evaluacion(models.Model):
    ESTADOS = [(estado.value, estado.etiqueta) for estado in Estado]

    organizacion = models.ForeignKey(Organizacion, on_delete=models.PROTECT, related_name="evaluaciones")
    norma = models.ForeignKey(Norma, on_delete=models.PROTECT, related_name="evaluaciones")
    evaluador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="evaluaciones")
    fecha = models.DateField(default=timezone.localdate)
    porcentaje = models.DecimalField(max_digits=7, decimal_places=4, null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=Estado.NO_INICIADO.value)
    cerrada = models.BooleanField(default=False)

    class Meta:
        verbose_name = "evaluación"
        verbose_name_plural = "evaluaciones"
        ordering = ["-fecha", "-id"]

    def __str__(self):
        return f"{self.organizacion} · {self.norma.codigo} · {self.fecha}"


class Respuesta(models.Model):
    VALORES = [(valor.value, valor.etiqueta) for valor in Valor]

    evaluacion = models.ForeignKey(Evaluacion, on_delete=models.CASCADE, related_name="respuestas")
    item = models.ForeignKey(Item, on_delete=models.PROTECT, related_name="respuestas")
    valor = models.CharField(max_length=2, choices=VALORES, blank=True)
    observacion = models.TextField(blank=True)
    responsable = models.CharField(max_length=120, blank=True)
    fecha = models.DateField(null=True, blank=True)
    accion_mejora = models.TextField(blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["evaluacion", "item"], name="respuesta_unica_por_item")]

    def __str__(self):
        return f"{self.item.codigo}: {self.valor or '—'}"


class Evidencia(models.Model):
    class Tipo(models.TextChoices):
        ARCHIVO = "archivo", "Archivo"
        ENLACE = "enlace", "Enlace"

    respuesta = models.ForeignKey(Respuesta, on_delete=models.CASCADE, related_name="evidencias")
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    ruta = models.CharField(max_length=500, help_text="Ruta del archivo guardado o URL http/https")
    descripcion = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.descripcion or self.ruta
