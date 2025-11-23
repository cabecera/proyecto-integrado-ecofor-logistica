from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType


class Command(BaseCommand):
    help = 'Crea los grupos de usuarios del sistema con sus permisos correspondientes'

    def handle(self, *args, **options):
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

            if creado:
                self.stdout.write(self.style.SUCCESS(f'Grupo "{nombre_grupo}" creado'))
            else:
                self.stdout.write(f'Grupo "{nombre_grupo}" ya existe')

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
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'Error al obtener permisos de {app}: {e}'))

            # Asignar todos los permisos al grupo
            grupo.permissions.set(permisos)
            self.stdout.write(self.style.SUCCESS(
                f'  → {len(permisos)} permisos asignados al grupo "{nombre_grupo}"'
            ))

        self.stdout.write(self.style.SUCCESS('\n✓ Todos los grupos han sido creados/actualizados correctamente'))

