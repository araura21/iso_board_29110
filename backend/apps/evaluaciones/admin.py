from django.contrib import admin

from .models import Evaluacion, Evidencia, Organizacion, Respuesta


@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    list_display = ("organizacion", "norma", "fecha", "evaluador", "porcentaje", "estado", "cerrada")
    list_filter = ("estado", "cerrada", "norma")
    # Porcentaje y estado son calculados (RN-01, RN-02): no se editan a mano.
    readonly_fields = ("porcentaje", "estado")


admin.site.register([Organizacion, Respuesta, Evidencia])
