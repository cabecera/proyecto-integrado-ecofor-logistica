from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Carga, EstadoCarga


@receiver(post_save, sender=Carga)
def notificar_cambio_estado_carga(sender, instance, **kwargs):
    """Envía notificación cuando cambia el estado de una carga"""
    # Solo notificar si el estado cambió a uno importante
    estados_notificables = [
        EstadoCarga.EMBARCADA,
        EstadoCarga.EN_TRANSITO,
        EstadoCarga.ENTREGADA,
    ]

    if instance.estado in estados_notificables and instance.cliente:
        if instance.cliente.email:
            try:
                estado_display = dict(EstadoCarga.choices)[instance.estado]
                send_mail(
                    subject=f'Actualización de carga: {instance.codigo_barras}',
                    message=f'''
Su carga ha cambiado de estado:

Código de Barras: {instance.codigo_barras}
Nuevo Estado: {estado_display}
Cliente: {instance.cliente.nombre}
Especie: {instance.especie}
Volumen: {instance.volumen} m³

Puede acceder al sistema para ver más detalles.
                    ''',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[instance.cliente.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Error al enviar email: {e}")

