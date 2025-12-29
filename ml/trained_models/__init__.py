"""
Trained Models Package
======================

This package contains all trained ML models organized by objective.

Each objective has its own subdirectory containing:
- Model files (.joblib, .pkl, .h5)
- forms.py - Input forms
- utils.py - Data preparation and prediction utilities
- views.py - Django views

Available Objectives:
- classification_objet_social: Classify associations by social objective
- prediction_subvention: Predict subsidy amounts (future)
- analysis_digital: Digital presence analysis (future)
"""

# Import classification module for convenience
from . import classification_objet_social

__all__ = ['classification_objet_social']
