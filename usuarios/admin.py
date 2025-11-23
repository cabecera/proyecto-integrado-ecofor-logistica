from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(BaseUserAdmin):
    """Admin personalizado para el modelo Usuario"""

    list_display = ['username', 'email', 'get_full_name', 'get_grupo_display', 'activo', 'fecha_creacion']
    list_filter = ['activo', 'is_staff', 'is_superuser', 'groups', 'fecha_creacion']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-fecha_creacion']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Información Adicional', {
            'fields': ('telefono', 'cargo', 'activo')
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Información Adicional', {
            'fields': ('telefono', 'cargo', 'activo')
        }),
    )
