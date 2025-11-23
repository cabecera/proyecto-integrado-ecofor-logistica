from django.contrib import admin
from .models import Documento


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'cliente', 'contenedor', 'estado', 'subido_por', 'fecha_creacion']
    list_filter = ['tipo', 'estado', 'fecha_creacion', 'fecha_vencimiento']
    search_fields = ['nombre', 'cliente__nombre', 'contenedor__numero', 'descripcion']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion', 'get_tamaño_archivo']
    ordering = ['-fecha_creacion']

    fieldsets = (
        ('Información Básica', {
            'fields': ('tipo', 'nombre', 'archivo', 'get_tamaño_archivo')
        }),
        ('Asociaciones', {
            'fields': ('cliente', 'contenedor')
        }),
        ('Estado y Aprobación', {
            'fields': (
                'estado',
                'fecha_vencimiento',
                'subido_por',
                'aprobado_por',
                'fecha_aprobacion'
            )
        }),
        ('Descripción y Observaciones', {
            'fields': ('descripcion', 'observaciones')
        }),
        ('Sistema', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
