from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from clientes.models import Cliente
import uuid


class EstadoCarga(models.TextChoices):
    RECIBIDA = 'recibida', 'Recibida'
    ETIQUETADA = 'etiquetada', 'Etiquetada'
    CONSOLIDADA = 'consolidada', 'Consolidada'
    EN_TRATAMIENTO = 'en_tratamiento', 'En Tratamiento'
    EMBARCADA = 'embarcada', 'Embarcada'
    EN_TRANSITO = 'en_transito', 'En Tránsito'
    ENTREGADA = 'entregada', 'Entregada'


class Carga(models.Model):
    """Modelo para rollizos de pino con código de barras único"""

    codigo_barras = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Código de Barras',
        help_text='Código único para identificación del rollizo'
    )
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='cargas',
        verbose_name='Cliente'
    )
    especie = models.CharField(
        max_length=100,
        default='Pino',
        verbose_name='Especie'
    )
    diametro = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Diámetro (cm)'
    )
    largo = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Largo (m)'
    )
    volumen = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        validators=[MinValueValidator(0)],
        verbose_name='Volumen (m³)'
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoCarga.choices,
        default=EstadoCarga.RECIBIDA,
        verbose_name='Estado'
    )
    fecha_recepcion = models.DateTimeField(
        default=timezone.now,
        verbose_name='Fecha de Recepción'
    )
    fecha_etiquetado = models.DateTimeField(null=True, blank=True)
    fecha_consolidacion = models.DateTimeField(null=True, blank=True)
    fecha_tratamiento = models.DateTimeField(null=True, blank=True)
    fecha_embarque = models.DateTimeField(null=True, blank=True)
    lote = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name='Número de Lote',
        help_text='Número de lote o identificación del lote'
    )
    registrado_por = models.ForeignKey(
        'usuarios.Usuario',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cargas_registradas',
        verbose_name='Registrado por',
        help_text='Operador que registró esta carga'
    )
    observaciones = models.TextField(blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Carga'
        verbose_name_plural = 'Cargas'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['codigo_barras']),
            models.Index(fields=['estado']),
            models.Index(fields=['cliente', 'estado']),
        ]

    def __str__(self):
        return f"{self.codigo_barras} - {self.cliente.nombre} ({self.get_estado_display()})"

    def save(self, *args, **kwargs):
        """Genera código de barras automático si no existe"""
        if not self.codigo_barras:
            self.codigo_barras = f"ECF-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    def actualizar_estado(self, nuevo_estado, usuario=None):
        """Actualiza el estado de la carga y registra la fecha correspondiente"""
        self.estado = nuevo_estado
        ahora = timezone.now()

        if nuevo_estado == EstadoCarga.ETIQUETADA and not self.fecha_etiquetado:
            self.fecha_etiquetado = ahora
        elif nuevo_estado == EstadoCarga.CONSOLIDADA and not self.fecha_consolidacion:
            self.fecha_consolidacion = ahora
        elif nuevo_estado == EstadoCarga.EN_TRATAMIENTO and not self.fecha_tratamiento:
            self.fecha_tratamiento = ahora
        elif nuevo_estado == EstadoCarga.EMBARCADA and not self.fecha_embarque:
            self.fecha_embarque = ahora

        self.save()

        # Registrar en auditoría
        if usuario:
            from auditoria.models import Auditoria
            Auditoria.registrar(
                usuario=usuario,
                accion='actualizar_estado',
                modelo='Carga',
                objeto_id=self.id,
                detalles=f'Estado cambiado a: {self.get_estado_display()}'
            )
