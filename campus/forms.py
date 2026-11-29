
from django import forms
from .models import Iniciativa, Comentario


class IniciativaForm(forms.ModelForm):

    class Meta:
        model = Iniciativa
        fields = [
            "titulo",
            "descripcion",
            "fecha_inicio",
            "ods",
            "organizaciones",
        ]

        widgets = {
           "fecha_inicio": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "descripcion": forms.Textarea(attrs={"rows": 4}),
        }

class ComentarioForm(forms.ModelForm):

    class Meta:
        model = Comentario
        fields = ["autor", "texto"]
        labels = {"autor": "Tu nombre", "texto": "Comentario"}
        widgets = {"texto": forms.Textarea(attrs={"rows": 3})}