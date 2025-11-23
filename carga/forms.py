from django import forms
from .models import Carga, EstadoCarga
from clientes.models import Cliente


class CargaForm(forms.ModelForm):
    """Formulario para registrar nueva carga"""

    class Meta:
        model = Carga
        fields = [
            'cliente', 'especie', 'diametro', 'largo', 'volumen',
            'lote', 'observaciones'
        ]
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'especie': forms.TextInput(attrs={'class': 'form-control', 'value': 'Pino'}),
            'diametro': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'largo': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'volumen': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'min': '0'}),
            'lote': forms.TextInput(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cliente'].queryset = Cliente.objects.filter(activo=True)
        self.fields['cliente'].label = 'Cliente *'
        self.fields['especie'].label = 'Especie'
        self.fields['diametro'].label = 'Diámetro (cm) *'
        self.fields['largo'].label = 'Largo (m) *'
        self.fields['volumen'].label = 'Volumen (m³) *'
        self.fields['lote'].label = 'Número de Lote'
        self.fields['lote'].help_text = 'Identificación del lote (opcional)'
        self.fields['observaciones'].label = 'Observaciones'
        self.fields['observaciones'].required = False


class EditarCargaForm(forms.ModelForm):
    """Formulario para editar carga existente"""

    class Meta:
        model = Carga
        fields = [
            'cliente', 'especie', 'diametro', 'largo', 'volumen',
            'lote', 'estado', 'observaciones', 'activo'
        ]
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'especie': forms.TextInput(attrs={'class': 'form-control'}),
            'diametro': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'largo': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'volumen': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'min': '0'}),
            'lote': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cliente'].queryset = Cliente.objects.filter(activo=True)
        self.fields['estado'].choices = EstadoCarga.choices

