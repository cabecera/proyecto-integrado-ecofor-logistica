from django.db import models
from django.utils import timezone
from usuarios.models import Usuario


class TipoAccion(models.TextChoices):
    CREAR = 'crear', 'Crear'
    ACTUALIZAR = 'actualizar', 'Actualizar'
    ELIMINAR = 'eliminar', 'Eliminar'
    ACTUALIZAR_ESTADO = 'actualizar_estado', 'Actualizar Estado'
    SUBIR_DOCUMENTO = 'subir_documento', 'Subir Documento'
    DESCARGAR_DOCUMENTO = 'descargar_documento', 'Descargar Documento'
    APROBAR_DOCUMENTO = 'aprobar_documento', 'Aprobar Documento'
    RECHAZAR_DOCUMENTO = 'rechazar_documento', 'Rechazar Documento'
    LOGIN = 'login', 'Inicio de Sesión'
    LOGOUT = 'logout', 'Cierre de Sesión'
    OTRO = 'otro', 'Otro'


class Auditoria(models.Model):
    """Modelo para registro de auditoría de acciones del sistema"""

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        related_name='acciones_auditoria',
        verbose_name='Usuario'
    )
    accion = models.CharField(
        max_length=30,
        choices=TipoAccion.choices,
        verbose_name='Acción'
    )
    modelo = models.CharField(
        max_length=50,
        verbose_name='Modelo Afectado'
    )
    objeto_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='ID del Objeto'
    )
    detalles = models.TextField(
        blank=True,
        null=True,
        verbose_name='Detalles'
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='Dirección IP'
    )
    user_agent = models.TextField(
        blank=True,
        null=True,
        verbose_name='User Agent'
    )
    fecha = models.DateTimeField(
        default=timezone.now,
        verbose_name='Fecha y Hora'
    )

    class Meta:
        verbose_name = 'Registro de Auditoría'
        verbose_name_plural = 'Registros de Auditoría'
        ordering = ['-fecha']
        indexes = [
            models.Index(fields=['usuario', 'fecha']),
            models.Index(fields=['modelo', 'fecha']),
            models.Index(fields=['accion', 'fecha']),
        ]

    def __str__(self):
        usuario_str = self.usuario.username if self.usuario else 'Sistema'
        return f"{usuario_str} - {self.get_accion_display()} - {self.modelo} ({self.fecha})"

    @classmethod
    def registrar(cls, usuario=None, accion=None, modelo=None, objeto_id=None,
                  detalles=None, request=None):
        """Método helper para registrar acciones de auditoría"""
        ip_address = None
        user_agent = None

        if request:
            ip_address = cls.get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')

        return cls.objects.create(
            usuario=usuario,
            accion=accion or TipoAccion.OTRO,
            modelo=modelo or '',
            objeto_id=objeto_id,
            detalles=detalles,
            ip_address=ip_address,
            user_agent=user_agent
        )

    @staticmethod
    def get_client_ip(request):
        """Obtiene la IP real del cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
