from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from .models import Usuario


@receiver(post_migrate)
def crear_grupos_usuarios(sender, **kwargs):
    """Crea los grupos de usuarios después de las migraciones"""

    grupos_config = {
        'administrador': {
            'descripcion': 'Acceso total al sistema',
            'permisos': ['add', 'change', 'delete', 'view']
        },
        'operador': {
            'descripcion': 'Registro de carga y documentos',
            'permisos': ['add', 'change', 'view']
        },
        'cliente': {
            'descripcion': 'Solo ver sus embarques y documentos',
            'permisos': ['view']
        },
        'documental': {
            'descripcion': 'Gestión de certificados oficiales',
            'permisos': ['add', 'change', 'view']
        }
    }

    # Obtener todos los ContentTypes de las apps del proyecto
    apps = ['usuarios', 'clientes', 'carga', 'contenedores', 'documentos', 'auditoria']

    for nombre_grupo, config in grupos_config.items():
        grupo, creado = Group.objects.get_or_create(name=nombre_grupo)

        # Asignar permisos según el tipo de grupo
        permisos = []

        for app in apps:
            try:
                content_types = ContentType.objects.filter(app_label=app)

                for content_type in content_types:
                    for permiso_codigo in config['permisos']:
                        codigo_permiso = f'{permiso_codigo}_{content_type.model}'
                        permiso = Permission.objects.filter(
                            content_type=content_type,
                            codename=codigo_permiso
                        ).first()

                        if permiso:
                            permisos.append(permiso)
            except Exception:
                pass

        # Asignar todos los permisos al grupo
        grupo.permissions.set(permisos)
        if creado:
            print(f"✓ Grupo '{nombre_grupo}' creado con {len(permisos)} permisos")

