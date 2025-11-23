from django.contrib import admin
from .models import Carga, EstadoCarga


@admin.register(Carga)
class CargaAdmin(admin.ModelAdmin):
    list_display = ['codigo_barras', 'cliente', 'lote', 'especie', 'volumen', 'estado', 'registrado_por', 'fecha_recepcion', 'activo']
    list_filter = ['estado', 'especie', 'activo', 'fecha_recepcion', 'cliente', 'registrado_por']
    search_fields = ['codigo_barras', 'lote', 'cliente__nombre', 'observaciones']
    readonly_fields = ['codigo_barras', 'fecha_creacion', 'fecha_actualizacion']
    ordering = ['-fecha_creacion']

    fieldsets = (
        ('Identificación', {
            'fields': ('codigo_barras', 'cliente', 'especie', 'lote')
        }),
        ('Medidas', {
            'fields': ('diametro', 'largo', 'volumen')
        }),
        ('Estado y Fechas', {
            'fields': (
                'estado',
                'fecha_recepcion',
                'fecha_etiquetado',
                'fecha_consolidacion',
                'fecha_tratamiento',
                'fecha_embarque'
            )
        }),
        ('Registro', {
            'fields': ('registrado_por',)
        }),
        ('Observaciones', {
            'fields': ('observaciones',)
        }),
        ('Sistema', {
            'fields': ('activo', 'fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
