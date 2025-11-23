from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
from clientes.models import Cliente
from carga.models import Carga


class EstadoContenedor(models.TextChoices):
    EN_PREPARACION = 'en_preparacion', 'En Preparación'
    LISTO = 'listo', 'Listo para Embarque'
    EMBARCADO = 'embarcado', 'Embarcado'
    EN_TRANSITO = 'en_transito', 'En Tránsito'
    ENTREGADO = 'entregado', 'Entregado'


class Contenedor(models.Model):
    """Modelo para contenedores que agrupan carga"""

    numero_validator = RegexValidator(
        regex=r'^[A-Z]{4}\d{7}$',
        message='El número de contenedor debe tener el formato: ABCD1234567'
    )

    numero = models.CharField(
        max_length=11,
        unique=True,
        validators=[numero_validator],
        verbose_name='Número de Contenedor'
    )
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='contenedores',
        verbose_name='Cliente'
    )
    tipo = models.CharField(
        max_length=20,
        default='40HC',
        choices=[
            ('20', '20 pies'),
            ('40', '40 pies'),
            ('40HC', '40 pies High Cube'),
        ],
        verbose_name='Tipo de Contenedor'
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoContenedor.choices,
        default=EstadoContenedor.EN_PREPARACION,
        verbose_name='Estado'
    )
    cargas = models.ManyToManyField(
        Carga,
        related_name='contenedores',
        verbose_name='Cargas',
        blank=True
    )
    puerto_origen = models.CharField(
        max_length=100,
        default='Valparaíso',
        verbose_name='Puerto de Origen'
    )
    puerto_destino = models.CharField(
        max_length=100,
        verbose_name='Puerto de Destino'
    )
    fecha_embarque = models.DateField(null=True, blank=True, verbose_name='Fecha de Embarque')
    fecha_salida = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de Salida')
    fecha_llegada = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de Llegada')
    naviera = models.CharField(max_length=100, blank=True, null=True, verbose_name='Naviera')
    numero_viaje = models.CharField(max_length=50, blank=True, null=True, verbose_name='Número de Viaje')
    observaciones = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Contenedor'
        verbose_name_plural = 'Contenedores'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['numero']),
            models.Index(fields=['estado']),
            models.Index(fields=['cliente', 'estado']),
        ]

    def __str__(self):
        return f"{self.numero} - {self.cliente.nombre} ({self.get_estado_display()})"

    def get_total_cargas(self):
        """Retorna el total de cargas en el contenedor"""
        return self.cargas.count()

    def get_volumen_total(self):
        """Calcula el volumen total de las cargas en el contenedor"""
        return self.cargas.aggregate(
            total=models.Sum('volumen')
        )['total'] or 0

    def get_peso_total(self):
        """Calcula el peso total estimado (volumen * densidad promedio)"""
        volumen_total = self.get_volumen_total()
        # Densidad promedio del pino: ~500 kg/m³
        return volumen_total * 500

    def puede_embarcar(self):
        """Verifica si el contenedor puede ser embarcado"""
        return (
            self.estado == EstadoContenedor.LISTO and
            self.cargas.exists() and
            self.puerto_destino and
            self.fecha_embarque
        )


class PackingList(models.Model):
    """Modelo para packing lists asociadas a contenedores"""

    contenedor = models.ForeignKey(
        Contenedor,
        on_delete=models.CASCADE,
        related_name='packing_lists',
        verbose_name='Contenedor'
    )
    numero = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Número de Packing List'
    )
    fecha_emision = models.DateField(default=timezone.now, verbose_name='Fecha de Emisión')
    descripcion = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Packing List'
        verbose_name_plural = 'Packing Lists'
        ordering = ['-fecha_emision']

    def __str__(self):
        return f"PL-{self.numero} - {self.contenedor.numero}"
