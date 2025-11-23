from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from .models import Usuario
from clientes.models import Cliente


class UsuarioForm(UserCreationForm):
    """Formulario para crear usuarios"""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=False, label='Nombre')
    last_name = forms.CharField(max_length=30, required=False, label='Apellido')
    telefono = forms.CharField(max_length=20, required=False, label='Teléfono')
    cargo = forms.CharField(max_length=100, required=False, label='Cargo')
    grupo = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=True,
        label='Rol/Grupo',
        help_text='Seleccione el rol del usuario'
    )
    cliente = forms.ModelChoiceField(
        queryset=Cliente.objects.filter(activo=True),
        required=False,
        label='Cliente Asociado',
        help_text='Solo para usuarios con rol "Cliente"'
    )

    class Meta:
        model = Usuario
        fields = ('username', 'email', 'first_name', 'last_name', 'telefono', 'cargo', 'grupo', 'cliente', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar solo los grupos del sistema
        self.fields['grupo'].queryset = Group.objects.filter(
            name__in=['administrador', 'operador', 'cliente', 'documental']
        )
        # Agregar clases de Bootstrap a los campos
        for field_name, field in self.fields.items():
            if field_name not in ['activo']:
                field.widget.attrs.update({'class': 'form-control'})

    def clean(self):
        cleaned_data = super().clean()
        grupo = cleaned_data.get('grupo')
        cliente = cleaned_data.get('cliente')

        # Si el rol es cliente, el cliente es obligatorio
        if grupo and grupo.name == 'cliente' and not cliente:
            raise forms.ValidationError({
                'cliente': 'Debe seleccionar un cliente cuando el rol es "Cliente"'
            })

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Asignar al grupo seleccionado
            grupo = self.cleaned_data['grupo']
            user.groups.add(grupo)

            # Si es cliente, asociar al cliente
            if grupo.name == 'cliente' and self.cleaned_data.get('cliente'):
                cliente = self.cleaned_data['cliente']
                cliente.usuario_asociado = user
                cliente.save()

        return user


class EditarUsuarioForm(forms.ModelForm):
    """Formulario para editar usuarios existentes"""

    grupo = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=True,
        label='Rol/Grupo'
    )
    cliente = forms.ModelChoiceField(
        queryset=Cliente.objects.filter(activo=True),
        required=False,
        label='Cliente Asociado',
        help_text='Solo para usuarios con rol "Cliente"'
    )

    class Meta:
        model = Usuario
        fields = ('username', 'email', 'first_name', 'last_name', 'telefono', 'cargo', 'activo', 'grupo', 'cliente')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar solo los grupos del sistema
        self.fields['grupo'].queryset = Group.objects.filter(
            name__in=['administrador', 'operador', 'cliente', 'documental']
        )
        # Si el usuario ya existe, mostrar su grupo actual y cliente asociado
        if self.instance and self.instance.pk:
            grupo_actual = self.instance.groups.first()
            if grupo_actual:
                self.fields['grupo'].initial = grupo_actual

            # Mostrar el cliente asociado si existe
            cliente_asociado = Cliente.objects.filter(usuario_asociado=self.instance).first()
            if cliente_asociado:
                self.fields['cliente'].initial = cliente_asociado
        # Agregar clases de Bootstrap a los campos
        for field_name, field in self.fields.items():
            if field_name not in ['activo']:
                field.widget.attrs.update({'class': 'form-control'})
            if field_name == 'activo':
                field.widget.attrs.update({'class': 'form-check-input'})

    def clean(self):
        cleaned_data = super().clean()
        grupo = cleaned_data.get('grupo')
        cliente = cleaned_data.get('cliente')

        # Si el rol es cliente, el cliente es obligatorio
        if grupo and grupo.name == 'cliente' and not cliente:
            raise forms.ValidationError({
                'cliente': 'Debe seleccionar un cliente cuando el rol es "Cliente"'
            })

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            # Actualizar grupo
            grupo = self.cleaned_data['grupo']
            user.groups.clear()
            user.groups.add(grupo)

            # Si es cliente, asociar al cliente
            if grupo.name == 'cliente' and self.cleaned_data.get('cliente'):
                cliente = self.cleaned_data['cliente']
                cliente.usuario_asociado = user
                cliente.save()
            elif grupo.name != 'cliente':
                # Si cambió de cliente a otro rol, desasociar cliente
                Cliente.objects.filter(usuario_asociado=user).update(usuario_asociado=None)

        return user

