from django.db import models
from django.core.validators import RegexValidator
from usuarios.models import Usuario


class Cliente(models.Model):
    """Modelo para empresas exportadoras (clientes)"""

    rut_validator = RegexValidator(
        regex=r'^\d{7,8}-[\dkK]{1}$',
        message='El RUT debe tener el formato: 12345678-9'
    )

    nombre = models.CharField(max_length=200, verbose_name='Razón Social')
    rut = models.CharField(
        max_length=12,
        validators=[rut_validator],
        unique=True,
        verbose_name='RUT'
    )
    direccion = models.TextField(blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    contacto_principal = models.CharField(max_length=100, blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    usuario_asociado = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cliente_asociado',
        verbose_name='Usuario Asociado'
    )

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.rut})"

    def get_total_embarques(self):
        """Retorna el total de contenedores (embarques) del cliente"""
        try:
            return self.contenedores.count()
        except AttributeError:
            # Fallback si la relación no existe
            return 0

    def get_embarques_activos(self):
        """Retorna los contenedores activos del cliente"""
        try:
            from contenedores.models import EstadoContenedor
            return self.contenedores.filter(
                estado__in=[EstadoContenedor.EMBARCADO, EstadoContenedor.EN_TRANSITO]
            ).count()
        except AttributeError:
            # Fallback si la relación no existe
            return 0
