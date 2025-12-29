"""
ML Application Models
=====================

Database models for tracking objectives, model configurations, and prediction history.
These complement the in-memory model registry for persistence and analytics.
"""

from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model
import json


class Objective(models.Model):
    """
    Represents an analytical objective that can have multiple ML models.
    
    Examples:
        - "classification_objet_social" - Classify charity objectives
        - "prediction_subvention" - Predict grant eligibility
        - "analysis_digital_adoption" - Analyze digital tool adoption
    """
    
    slug = models.SlugField(
        max_length=100, 
        unique=True,
        help_text="Unique identifier for the objective (e.g., 'classification_objet_social')"
    )
    name = models.CharField(
        max_length=200,
        help_text="Display name for the objective"
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed description of what this objective analyzes"
    )
    icon = models.CharField(
        max_length=100, 
        blank=True,
        help_text="Icon class or SVG path for UI display"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this objective is available for use"
    )
    order = models.IntegerField(
        default=0,
        help_text="Display order in the UI"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'name']
        verbose_name = "Objective"
        verbose_name_plural = "Objectives"
    
    def __str__(self):
        return self.name
    
    def get_models(self):
        """Get all active ML models for this objective."""
        return self.ml_models.filter(is_active=True)
    
    def get_default_model(self):
        """Get the default model for this objective."""
        return self.ml_models.filter(is_active=True, is_default=True).first()


class MLModelConfig(models.Model):
    """
    Database representation of an ML model configuration.
    
    This stores metadata and settings for models registered in the ModelRegistry.
    It provides persistence for model configuration and enables admin management.
    """
    
    MODEL_TYPE_CHOICES = [
        ('classification', 'Classification'),
        ('regression', 'Regression'),
        ('clustering', 'Clustering'),
        ('nlp', 'Natural Language Processing'),
        ('other', 'Other'),
    ]
    
    LOAD_STRATEGY_CHOICES = [
        ('lazy', 'Lazy (on first use)'),
        ('eager', 'Eager (on startup)'),
        ('on_demand', 'On Demand'),
    ]
    
    objective = models.ForeignKey(
        Objective,
        on_delete=models.CASCADE,
        related_name='ml_models',
        help_text="The objective this model belongs to"
    )
    model_id = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Unique identifier matching the registry (e.g., 'svm_objet_social_v1')"
    )
    name = models.CharField(
        max_length=200,
        help_text="Display name for the model"
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed description of the model and its use case"
    )
    model_type = models.CharField(
        max_length=20,
        choices=MODEL_TYPE_CHOICES,
        default='classification'
    )
    version = models.CharField(
        max_length=50, 
        default='1.0.0'
    )
    
    # Model file path (relative to ML_MODELS_DIR or absolute)
    model_path = models.CharField(
        max_length=500,
        blank=True,
        help_text="Path to the model file"
    )
    
    # Performance metrics (stored as JSON)
    metrics = models.JSONField(
        default=dict,
        blank=True,
        help_text="Model performance metrics (accuracy, precision, etc.)"
    )
    
    # Input/Output schema (stored as JSON)
    input_schema = models.JSONField(
        default=dict,
        blank=True,
        help_text="Expected input fields and their types"
    )
    output_classes = models.JSONField(
        default=list,
        blank=True,
        help_text="Possible output classes for classification models"
    )
    
    # Configuration
    load_strategy = models.CharField(
        max_length=20,
        choices=LOAD_STRATEGY_CHOICES,
        default='lazy'
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this model is available for predictions"
    )
    is_default = models.BooleanField(
        default=False,
        help_text="Whether this is the default model for the objective"
    )
    
    # Timestamps
    trained_at = models.DateTimeField(
        null=True, 
        blank=True,
        help_text="When the model was trained"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_default', 'name']
        verbose_name = "ML Model Configuration"
        verbose_name_plural = "ML Model Configurations"
        constraints = [
            # Only one default model per objective
            models.UniqueConstraint(
                fields=['objective'],
                condition=models.Q(is_default=True),
                name='unique_default_per_objective'
            )
        ]
    
    def __str__(self):
        return f"{self.name} ({self.version})"
    
    def save(self, *args, **kwargs):
        # If this is being set as default, unset other defaults
        if self.is_default:
            MLModelConfig.objects.filter(
                objective=self.objective, 
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class PredictionLog(models.Model):
    """
    Logs predictions for analytics, debugging, and audit purposes.
    
    Stores input data, predictions, and metadata for each prediction request.
    Useful for:
        - Monitoring model performance in production
        - Debugging prediction issues
        - Training data collection for model improvements
        - Usage analytics
    """
    
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('error', 'Error'),
        ('timeout', 'Timeout'),
    ]
    
    # Link to model configuration (nullable for registry-only models)
    model_config = models.ForeignKey(
        MLModelConfig,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='predictions'
    )
    
    # Model identification (for when model_config is null)
    model_id = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Model ID from the registry"
    )
    objective = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Objective slug"
    )
    
    # Input and output data (stored as JSON)
    input_data = models.JSONField(
        default=dict,
        help_text="The input data sent for prediction"
    )
    prediction = models.CharField(
        max_length=500,
        help_text="The predicted value"
    )
    confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Confidence score (0-1)"
    )
    probabilities = models.JSONField(
        null=True,
        blank=True,
        help_text="Probability distribution across classes"
    )
    
    # Request metadata
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='success'
    )
    error_message = models.TextField(
        blank=True,
        help_text="Error message if prediction failed"
    )
    latency_ms = models.FloatField(
        null=True,
        blank=True,
        help_text="Time taken for prediction in milliseconds"
    )
    
    # User tracking (optional)
    user = models.ForeignKey(
        get_user_model(),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ml_predictions'
    )
    session_key = models.CharField(
        max_length=100,
        blank=True,
        help_text="Session key for anonymous users"
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )
    
    # Feedback (for model improvement)
    feedback_correct = models.BooleanField(
        null=True,
        blank=True,
        help_text="User feedback on prediction correctness"
    )
    feedback_comment = models.TextField(
        blank=True,
        help_text="User feedback comment"
    )
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Prediction Log"
        verbose_name_plural = "Prediction Logs"
        indexes = [
            models.Index(fields=['model_id', 'created_at']),
            models.Index(fields=['objective', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.model_id}: {self.prediction} ({self.created_at})"
    
    @classmethod
    def log_prediction(cls, model_id, objective, input_data, result, request=None):
        """
        Convenience method to log a prediction.
        
        Args:
            model_id: The model ID used
            objective: The objective slug
            input_data: The input data dictionary
            result: PredictionResult object or dict
            request: Optional Django request for user/session tracking
        """
        log_entry = cls(
            model_id=model_id,
            objective=objective,
            input_data=input_data,
        )
        
        # Handle both PredictionResult objects and dicts
        if hasattr(result, 'to_dict'):
            result = result.to_dict()
        
        log_entry.prediction = str(result.get('prediction', ''))
        log_entry.confidence = result.get('confidence')
        log_entry.probabilities = result.get('probabilities')
        log_entry.latency_ms = result.get('latency_ms')
        log_entry.status = 'success'
        
        # Track user/session if request provided
        if request:
            if request.user.is_authenticated:
                log_entry.user = request.user
            log_entry.session_key = request.session.session_key or ''
            log_entry.ip_address = cls._get_client_ip(request)
        
        # Try to link to model config
        try:
            log_entry.model_config = MLModelConfig.objects.get(model_id=model_id)
        except MLModelConfig.DoesNotExist:
            pass
        
        log_entry.save()
        return log_entry
    
    @classmethod
    def log_error(cls, model_id, objective, input_data, error, request=None):
        """Log a failed prediction."""
        log_entry = cls(
            model_id=model_id,
            objective=objective,
            input_data=input_data,
            prediction='',
            status='error',
            error_message=str(error),
        )
        
        if request:
            if request.user.is_authenticated:
                log_entry.user = request.user
            log_entry.session_key = request.session.session_key or ''
            log_entry.ip_address = cls._get_client_ip(request)
        
        log_entry.save()
        return log_entry
    
    @staticmethod
    def _get_client_ip(request):
        """Extract client IP from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')
