from django.contrib import admin
from .models import Contenedor, PackingList


class PackingListInline(admin.TabularInline):
    model = PackingList
    extra = 0
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']


@admin.register(Contenedor)
class ContenedorAdmin(admin.ModelAdmin):
    list_display = ['numero', 'cliente', 'tipo', 'estado', 'get_total_cargas', 'fecha_embarque', 'fecha_creacion']
    list_filter = ['estado', 'tipo', 'fecha_embarque', 'cliente']
    search_fields = ['numero', 'cliente__nombre', 'puerto_destino', 'naviera']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    filter_horizontal = ['cargas']
    inlines = [PackingListInline]
    ordering = ['-fecha_creacion']

    fieldsets = (
        ('Identificación', {
            'fields': ('numero', 'tipo', 'cliente')
        }),
        ('Estado y Fechas', {
            'fields': (
                'estado',
                'fecha_embarque',
                'fecha_salida',
                'fecha_llegada'
            )
        }),
        ('Información de Embarque', {
            'fields': ('puerto_origen', 'puerto_destino', 'naviera', 'numero_viaje')
        }),
        ('Cargas', {
            'fields': ('cargas',)
        }),
        ('Observaciones', {
            'fields': ('observaciones',)
        }),
        ('Sistema', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PackingList)
class PackingListAdmin(admin.ModelAdmin):
    list_display = ['numero', 'contenedor', 'fecha_emision', 'fecha_creacion']
    list_filter = ['fecha_emision', 'fecha_creacion']
    search_fields = ['numero', 'contenedor__numero']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    ordering = ['-fecha_emision']
