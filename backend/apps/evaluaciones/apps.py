from django.apps import AppConfig


class EvaluacionesConfig(AppConfig):
    name = "apps.evaluaciones"
    label = "evaluaciones"
    verbose_name = "Evaluaciones y tablero"

    def ready(self):
        from . import signals  # noqa: F401  registra el recálculo automático
