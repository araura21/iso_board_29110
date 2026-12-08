from django import forms

from .models import Evaluacion, Organizacion

# Tamaño máximo de una VSE según la propuesta del modelo de datos: se advierte, no se rechaza.
LIMITE_PERSONAS_VSE = 25


class OrganizacionForm(forms.ModelForm):
    """Registro de una organización o proyecto (RF-05). Los tres campos son obligatorios."""

    class Meta:
        model = Organizacion
        fields = ["nombre", "numero_personas", "perfil_objetivo"]
        labels = {"numero_personas": "Tamaño del equipo (personas)", "perfil_objetivo": "Perfil objetivo"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["perfil_objetivo"].queryset = self.fields["perfil_objetivo"].queryset.select_related("familia")
        self.fields["perfil_objetivo"].label_from_instance = lambda p: f"{p.nombre} ({p.familia})"
        self.fields["numero_personas"].min_value = 1
        for campo in self.fields.values():
            campo.widget.attrs["class"] = "form-select" if isinstance(campo.widget, forms.Select) else "form-control"

    @property
    def supera_limite_vse(self) -> bool:
        return self.cleaned_data["numero_personas"] > LIMITE_PERSONAS_VSE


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
