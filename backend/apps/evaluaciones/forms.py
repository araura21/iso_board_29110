from django import forms

from .models import Evaluacion


class ComparacionForm(forms.Form):
    """Elige dos evaluaciones del historial de una norma y organización (RF-14)."""

    anterior = forms.ModelChoiceField(queryset=Evaluacion.objects.none(), label="Evaluación A")
    posterior = forms.ModelChoiceField(queryset=Evaluacion.objects.none(), label="Evaluación B")

    def __init__(self, *args, evaluaciones, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in ("anterior", "posterior"):
            self.fields[campo].queryset = evaluaciones
            self.fields[campo].label_from_instance = lambda e: f"{e.fecha:%d/%m/%Y} · {e.evaluador}"

    def clean(self):
        datos = super().clean()
        if datos.get("anterior") and datos.get("anterior") == datos.get("posterior"):
            raise forms.ValidationError("Seleccione dos evaluaciones distintas.")
        return datos
