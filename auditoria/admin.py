from django.contrib import admin
from .models import Auditoria


@admin.register(Auditoria)
class AuditoriaAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'accion', 'modelo', 'objeto_id', 'ip_address', 'fecha']
    list_filter = ['accion', 'modelo', 'fecha']
    search_fields = ['usuario__username', 'modelo', 'detalles', 'ip_address']
    readonly_fields = ['usuario', 'accion', 'modelo', 'objeto_id', 'detalles',
                       'ip_address', 'user_agent', 'fecha']
    ordering = ['-fecha']
    date_hierarchy = 'fecha'

    fieldsets = (
        ('Información de la Acción', {
            'fields': ('usuario', 'accion', 'modelo', 'objeto_id', 'detalles')
        }),
        ('Información Técnica', {
            'fields': ('ip_address', 'user_agent', 'fecha'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        """No se pueden crear registros de auditoría manualmente"""
        return False

    def has_change_permission(self, request, obj=None):
        """No se pueden modificar registros de auditoría"""
        return False
