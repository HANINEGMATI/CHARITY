from django.apps import AppConfig


class MlConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ml'
    verbose_name = 'Machine Learning'
    
    def ready(self):
        """
        Called when Django starts. Register all ML models.
        
        This imports models_impl which uses @register_model decorators
        to automatically register models with the registry.
        """
        # Import to trigger model registration
        try:
            from . import models_impl  # noqa: F401
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Could not load ML models: {e}")
