"""
ML Application Package
=======================

Provides machine learning functionality for the charity platform.

This package includes:
- Model Registry System (registry.py)
- Model Implementations (models_impl.py)
- API Views (api.py)
- Django Models (models.py)
- Trained Models (trained_models/)

The models are auto-registered on import via the @register_model decorator.
"""

# Import registry to make it available
from .registry import registry, register_model, BaseMLModel, ModelConfig, PredictionResult

# Import model implementations to trigger registration
from . import models_impl

__all__ = [
    'registry',
    'register_model',
    'BaseMLModel',
    'ModelConfig',
    'PredictionResult',
]
