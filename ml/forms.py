"""
ML Forms - Backward Compatibility Module
=========================================

This module provides backward compatibility for imports.
Forms have been moved to their respective model directories.

For new code, import directly from the model module:
    from ml.trained_models.classification_objet_social.forms import PredictionForm
"""

# Re-export from new location for backward compatibility
from .trained_models.classification_objet_social.forms import PredictionForm

__all__ = ['PredictionForm']

