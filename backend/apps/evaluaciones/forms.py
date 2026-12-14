from django import forms
from django.utils import timezone

from apps.catalogo.models import Norma

from .models import Evaluacion, Organizacion
from .servicios.evidencias import (
    EXTENSIONES_PERMITIDAS,
    ErrorDeEvidencia,
    TAMANO_MAXIMO_MB,
    validar_archivo,
    validar_enlace,
)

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


class NuevaEvaluacionForm(forms.Form):
    """Inicia una evaluación nueva para una organización y una norma activa (HU-13)."""

    organizacion = forms.ModelChoiceField(queryset=Organizacion.objects.none(), label="Organización o proyecto")
    norma = forms.ModelChoiceField(queryset=Norma.objects.none(), label="Norma a evaluar")
    fecha = forms.DateField(
        label="Fecha de evaluación",
        required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d"),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["organizacion"].queryset = Organizacion.objects.select_related("perfil_objetivo").order_by("nombre")
        self.fields["norma"].queryset = Norma.objects.filter(activa=True).select_related("familia").order_by("codigo")
        self.fields["organizacion"].widget.attrs["class"] = "form-select"
        self.fields["norma"].widget.attrs["class"] = "form-select"
        self.fields["fecha"].initial = timezone.localdate()


class DetalleRespuestaForm(forms.Form):
    """Observación, responsable y fecha de un ítem evaluado (HU-14, RF-08)."""

    observacion = forms.CharField(
        label="Observación",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3, "class": "form-control", "placeholder": "Hallazgos o comentarios"}),
    )
    responsable = forms.CharField(
        label="Responsable",
        max_length=120,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre o rol responsable"}),
    )
    fecha = forms.DateField(
        label="Fecha",
        required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d"),
    )


class EvidenciaEnlaceForm(forms.Form):
    """Adjunta un enlace http/https como evidencia (HU-14, RF-08)."""

    url = forms.CharField(
        label="Enlace (http o https)",
        max_length=500,
        widget=forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
    )
    descripcion = forms.CharField(
        label="Descripción (opcional)",
        max_length=300,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Acta de reunión en repositorio"}),
    )

    def clean_url(self):
        try:
            return validar_enlace(self.cleaned_data["url"])
        except ErrorDeEvidencia as error:
            raise forms.ValidationError(str(error)) from error


class EvidenciaArchivoForm(forms.Form):
    """Adjunta un archivo como evidencia con validación de tamaño y extensión (HU-14, RF-08)."""

    archivo = forms.FileField(
        label=f"Archivo (máx. {TAMANO_MAXIMO_MB} MB)",
        widget=forms.ClearableFileInput(
            attrs={"class": "form-control", "accept": ",".join(sorted(EXTENSIONES_PERMITIDAS))}
        ),
    )
    descripcion = forms.CharField(
        label="Descripción (opcional)",
        max_length=300,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej. Plan del proyecto firmado"}),
    )

    def clean_archivo(self):
        archivo = self.cleaned_data["archivo"]
        try:
            validar_archivo(archivo)
        except ErrorDeEvidencia as error:
            raise forms.ValidationError(str(error)) from error
        return archivo
