from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'rut', 'contacto_principal', 'email', 'activo', 'get_total_embarques', 'fecha_creacion']
    list_filter = ['activo', 'fecha_creacion']
    search_fields = ['nombre', 'rut', 'email', 'contacto_principal']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    ordering = ['nombre']

    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'rut', 'direccion')
        }),
        ('Contacto', {
            'fields': ('telefono', 'email', 'contacto_principal')
        }),
        ('Configuración', {
            'fields': ('usuario_asociado', 'activo')
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
