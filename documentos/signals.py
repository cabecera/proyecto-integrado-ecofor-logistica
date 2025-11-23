from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Documento, EstadoDocumento


@receiver(post_save, sender=Documento)
def notificar_documento_subido(sender, instance, created, **kwargs):
    """Envía notificación cuando se sube un nuevo documento"""
    if created:
        # Notificar al cliente si está asociado
        if instance.cliente and instance.cliente.email:
            try:
                send_mail(
                    subject=f'Nuevo documento subido: {instance.nombre}',
                    message=f'''
Se ha subido un nuevo documento asociado a su cuenta:

Tipo: {instance.get_tipo_display()}
Nombre: {instance.nombre}
Estado: {instance.get_estado_display()}

Puede acceder al sistema para ver y descargar el documento.
                    ''',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[instance.cliente.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Error al enviar email: {e}")

        # Notificar a usuarios documentales
        from usuarios.models import Usuario
        usuarios_documentales = Usuario.objects.filter(
            groups__name='documental',
            is_active=True
        )

        for usuario in usuarios_documentales:
            if usuario.email:
                try:
                    send_mail(
                        subject=f'Nuevo documento pendiente de revisión: {instance.nombre}',
                        message=f'''
Se ha subido un nuevo documento que requiere revisión:

Tipo: {instance.get_tipo_display()}
Nombre: {instance.nombre}
Cliente: {instance.cliente.nombre if instance.cliente else 'N/A'}
Subido por: {instance.subido_por.get_full_name() if instance.subido_por else 'N/A'}

Por favor revise el documento en el sistema.
                        ''',
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[usuario.email],
                        fail_silently=True,
                    )
                except Exception as e:
                    print(f"Error al enviar email: {e}")


@receiver(post_save, sender=Documento)
def notificar_documento_aprobado(sender, instance, **kwargs):
    """Envía notificación cuando se aprueba un documento"""
    if instance.estado == EstadoDocumento.APROBADO and instance.aprobado_por:
        # Notificar al cliente
        if instance.cliente and instance.cliente.email:
            try:
                send_mail(
                    subject=f'Documento aprobado: {instance.nombre}',
                    message=f'''
Su documento ha sido aprobado:

Tipo: {instance.get_tipo_display()}
Nombre: {instance.nombre}
Aprobado por: {instance.aprobado_por.get_full_name()}
Fecha de aprobación: {instance.fecha_aprobacion.strftime('%d/%m/%Y %H:%M')}

Puede acceder al sistema para descargar el documento.
                    ''',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[instance.cliente.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Error al enviar email: {e}")

        # Notificar a quien subió el documento
        if instance.subido_por and instance.subido_por.email and instance.subido_por != instance.aprobado_por:
            try:
                send_mail(
                    subject=f'Documento aprobado: {instance.nombre}',
                    message=f'''
El documento que subiste ha sido aprobado:

Tipo: {instance.get_tipo_display()}
Nombre: {instance.nombre}
Aprobado por: {instance.aprobado_por.get_full_name()}
                    ''',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[instance.subido_por.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Error al enviar email: {e}")

