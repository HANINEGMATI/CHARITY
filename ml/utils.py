"""
ML Utils - Backward Compatibility Module
=========================================

This module provides backward compatibility for imports.
Utilities have been moved to their respective model directories.

For new code, import directly from the model module:
    from ml.trained_models.classification_objet_social.utils import make_prediction
"""

# Re-export from new location for backward compatibility
from .trained_models.classification_objet_social.utils import (
    load_model,
    get_model,
    prepare_prediction_data,
    make_prediction,
)

# Legacy exports
model = get_model()

__all__ = [
    'load_model',
    'get_model', 
    'prepare_prediction_data',
    'make_prediction',
    'model',
]
