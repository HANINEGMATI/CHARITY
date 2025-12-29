"""
ML Views - Backward Compatibility Module
=========================================

This module provides backward compatibility for imports.
Views have been moved to their respective model directories.

For new code, import directly from the model module:
    from ml.trained_models.classification_objet_social.views import predict_view
"""

# Re-export from new location for backward compatibility
from .trained_models.classification_objet_social.views import (
    prediction_form_view,
    predict_view,
    activity_dashboard_view,
)

__all__ = [
    'prediction_form_view',
    'predict_view',
    'activity_dashboard_view',
]


