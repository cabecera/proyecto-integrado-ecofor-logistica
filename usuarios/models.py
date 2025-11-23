from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Usuario(AbstractUser):
    """Modelo de usuario personalizado que extiende AbstractUser"""

    telefono = models.CharField(max_length=20, blank=True, null=True)
    cargo = models.CharField(max_length=100, blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_grupo_display()})"

    def get_grupo_display(self):
        """Retorna el nombre del grupo principal del usuario"""
        grupos = self.groups.all()
        if grupos.exists():
            return grupos.first().name
        return 'Sin grupo'

    def es_administrador(self):
        """Verifica si el usuario es administrador"""
        return self.groups.filter(name='administrador').exists()

    def es_operador(self):
        """Verifica si el usuario es operador"""
        return self.groups.filter(name='operador').exists()

    def es_cliente(self):
        """Verifica si el usuario es cliente"""
        return self.groups.filter(name='cliente').exists()

    def es_documental(self):
        """Verifica si el usuario es documental"""
        return self.groups.filter(name='documental').exists()
