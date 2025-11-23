from django.apps import AppConfig


class ContenedoresConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'contenedores'

    def ready(self):
        import contenedores.signals