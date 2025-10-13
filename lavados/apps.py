from django.apps import AppConfig

class LavadosConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "lavados"

    def ready(self):
        # Importa las señales al iniciar la app
        from . import signals  # noqa
