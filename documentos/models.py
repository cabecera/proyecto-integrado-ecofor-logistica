from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils import timezone
from clientes.models import Cliente
from contenedores.models import Contenedor
from usuarios.models import Usuario
import os


def documento_upload_path(instance, filename):
    """Genera la ruta de almacenamiento para documentos"""
    tipo = instance.tipo.lower().replace(' ', '_')
    fecha = timezone.now().strftime('%Y/%m')
    return f'documentos/{tipo}/{fecha}/{filename}'


class TipoDocumento(models.TextChoices):
    SAG = 'sag', 'Certificado SAG'
    FACTURA = 'factura', 'Factura Comercial'
    PACKING_LIST = 'packing_list', 'Packing List'
    BOLETA_DESPACHO = 'boleta_despacho', 'Boleta de Despacho'
    CERTIFICADO_ORIGEN = 'certificado_origen', 'Certificado de Origen'
    BL = 'bl', 'Bill of Lading'
    OTRO = 'otro', 'Otro'


class EstadoDocumento(models.TextChoices):
    PENDIENTE = 'pendiente', 'Pendiente'
    APROBADO = 'aprobado', 'Aprobado'
    RECHAZADO = 'rechazado', 'Rechazado'
    VENCIDO = 'vencido', 'Vencido'


class Documento(models.Model):
    """Modelo para gestión de documentos del sistema"""

    tipo = models.CharField(
        max_length=30,
        choices=TipoDocumento.choices,
        verbose_name='Tipo de Documento'
    )
    nombre = models.CharField(
        max_length=200,
        verbose_name='Nombre del Documento'
    )
    archivo = models.FileField(
        upload_to=documento_upload_path,
        validators=[
            FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png'])
        ],
        verbose_name='Archivo'
    )
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='documentos',
        null=True,
        blank=True,
        verbose_name='Cliente'
    )
    contenedor = models.ForeignKey(
        Contenedor,
        on_delete=models.CASCADE,
        related_name='documentos',
        null=True,
        blank=True,
        verbose_name='Contenedor'
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoDocumento.choices,
        default=EstadoDocumento.PENDIENTE,
        verbose_name='Estado'
    )
    fecha_vencimiento = models.DateField(null=True, blank=True, verbose_name='Fecha de Vencimiento')
    descripcion = models.TextField(blank=True, null=True, verbose_name='Descripción')
    subido_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        related_name='documentos_subidos',
        verbose_name='Subido por'
    )
    aprobado_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos_aprobados',
        verbose_name='Aprobado por'
    )
    fecha_aprobacion = models.DateTimeField(null=True, blank=True)
    observaciones = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Documento'
        verbose_name_plural = 'Documentos'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['tipo']),
            models.Index(fields=['estado']),
            models.Index(fields=['cliente', 'tipo']),
        ]

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.nombre}"

    def get_extension(self):
        """Retorna la extensión del archivo"""
        return os.path.splitext(self.archivo.name)[1].lower()

    def get_tamaño_archivo(self):
        """Retorna el tamaño del archivo en formato legible"""
        if self.archivo:
            tamaño = self.archivo.size
            for unidad in ['B', 'KB', 'MB', 'GB']:
                if tamaño < 1024.0:
                    return f"{tamaño:.2f} {unidad}"
                tamaño /= 1024.0
        return "0 B"

    def esta_vencido(self):
        """Verifica si el documento está vencido"""
        if self.fecha_vencimiento:
            return timezone.now().date() > self.fecha_vencimiento
        return False

    def aprobar(self, usuario):
        """Aprueba el documento"""
        self.estado = EstadoDocumento.APROBADO
        self.aprobado_por = usuario
        self.fecha_aprobacion = timezone.now()
        self.save()

    def rechazar(self, usuario, motivo=None):
        """Rechaza el documento"""
        self.estado = EstadoDocumento.RECHAZADO
        if motivo:
            self.observaciones = motivo
        self.save()
