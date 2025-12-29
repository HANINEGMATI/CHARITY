"""
Classification Objet Social Module
===================================

This module contains all components for the SVM-based charity classification model.

Components:
- forms.py: Django forms for prediction input
- utils.py: Data preparation and prediction utilities  
- views.py: Django views for handling predictions
- svm_v1.joblib: Trained SVM model file

Usage:
    from ml.trained_models.classification_objet_social import (
        PredictionForm,
        make_prediction,
        prepare_prediction_data
    )
"""

from .forms import PredictionForm
from .utils import make_prediction, prepare_prediction_data, load_model
from .views import predict_view, prediction_form_view

__all__ = [
    'PredictionForm',
    'make_prediction',
    'prepare_prediction_data',
    'load_model',
    'predict_view',
    'prediction_form_view',
]
