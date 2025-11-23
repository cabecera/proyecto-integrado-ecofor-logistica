from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Contenedor, EstadoContenedor


@receiver(post_save, sender=Contenedor)
def notificar_cambio_estado_contenedor(sender, instance, **kwargs):
    """Envía notificación cuando cambia el estado de un contenedor"""
    # Solo notificar si el estado cambió a uno importante
    estados_notificables = [
        EstadoContenedor.EMBARCADO,
        EstadoContenedor.EN_TRANSITO,
        EstadoContenedor.ENTREGADO,
    ]

    if instance.estado in estados_notificables and instance.cliente:
        if instance.cliente.email:
            try:
                estado_display = dict(EstadoContenedor.choices)[instance.estado]
                message = f'''
Su contenedor ha cambiado de estado:

Número de Contenedor: {instance.numero}
Nuevo Estado: {estado_display}
Cliente: {instance.cliente.nombre}
Puerto Origen: {instance.puerto_origen}
Puerto Destino: {instance.puerto_destino}
Total de Cargas: {instance.get_total_cargas()}
Volumen Total: {instance.get_volumen_total()} m³
                '''
                if instance.fecha_embarque:
                    message += f"Fecha de Embarque: {instance.fecha_embarque.strftime('%d/%m/%Y')}\n"
                message += '''

Puede acceder al sistema para ver más detalles.
                '''
                send_mail(
                    subject=f'Actualización de contenedor: {instance.numero}',
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[instance.cliente.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Error al enviar email: {e}")

