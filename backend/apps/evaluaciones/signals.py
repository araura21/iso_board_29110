"""Recalcula porcentaje y estado de la evaluación cuando cambia una respuesta o evidencia (RF-09).

Así el cálculo se mantiene al día sin que cada vista (marcar ítems, adjuntar
evidencias, administración) tenga que acordarse de hacerlo.
"""
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Evidencia, Respuesta
from .servicios.resultados import recalcular_evaluacion


@receiver([post_save, post_delete], sender=Respuesta)
def _respuesta_cambiada(sender, instance: Respuesta, **kwargs):
    recalcular_evaluacion(instance.evaluacion)


@receiver([post_save, post_delete], sender=Evidencia)
def _evidencia_cambiada(sender, instance: Evidencia, **kwargs):
    recalcular_evaluacion(instance.respuesta.evaluacion)
