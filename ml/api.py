"""
ML API Views
============

RESTful API views for ML model operations.
Provides endpoints for:
    - Listing objectives and their models
    - Getting model details and input schemas
    - Making predictions (async-compatible)
    - Logging feedback on predictions

All views return JSON and support AJAX requests.
"""

import json
import logging
from functools import wraps

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.core.exceptions import ValidationError

from .registry import registry, PredictionResult
from .models import Objective, MLModelConfig, PredictionLog

logger = logging.getLogger(__name__)


def api_response(success=True, data=None, error=None, status=200):
    """
    Standardized API response format.
    
    Args:
        success: Whether the request was successful
        data: Response data (for success)
        error: Error message (for failure)
        status: HTTP status code
        
    Returns:
        JsonResponse
    """
    response = {
        'success': success,
    }
    
    if success:
        response['data'] = data or {}
    else:
        response['error'] = error or 'Unknown error'
    
    return JsonResponse(response, status=status)


def handle_exceptions(view_func):
    """Decorator to handle exceptions in API views."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            return view_func(request, *args, **kwargs)
        except ValidationError as e:
            logger.warning(f"Validation error: {e}")
            return api_response(
                success=False, 
                error=str(e), 
                status=400
            )
        except ValueError as e:
            logger.warning(f"Value error: {e}")
            return api_response(
                success=False, 
                error=str(e), 
                status=400
            )
        except Exception as e:
            logger.exception(f"Unexpected error in {view_func.__name__}")
            return api_response(
                success=False, 
                error="An unexpected error occurred. Please try again.",
                status=500
            )
    return wrapper


# =============================================================================
# Objective & Model Listing
# =============================================================================

@require_http_methods(["GET"])
@handle_exceptions
def list_objectives(request):
    """
    List all active objectives with their models.
    
    GET /ml/api/objectives/
    
    Response:
        {
            "success": true,
            "data": {
                "objectives": [
                    {
                        "slug": "classification_objet_social",
                        "name": "Classification Objet Social",
                        "description": "...",
                        "models_count": 2,
                        "models": [...]
                    }
                ]
            }
        }
    """
    # First try to get from database
    db_objectives = Objective.objects.filter(is_active=True).prefetch_related('ml_models')
    
    if db_objectives.exists():
        objectives_data = []
        for obj in db_objectives:
            models_data = []
            for model in obj.ml_models.filter(is_active=True):
                models_data.append({
                    'model_id': model.model_id,
                    'name': model.name,
                    'description': model.description,
                    'version': model.version,
                    'is_default': model.is_default,
                    'model_type': model.model_type,
                    'metrics': model.metrics,
                })
            
            objectives_data.append({
                'slug': obj.slug,
                'name': obj.name,
                'description': obj.description,
                'icon': obj.icon,
                'models_count': len(models_data),
                'models': models_data,
            })
    else:
        # Fallback to registry-only models
        objectives_data = []
        for objective_slug in registry.list_objectives():
            models = registry.list_models(objective=objective_slug)
            objectives_data.append({
                'slug': objective_slug,
                'name': objective_slug.replace('_', ' ').title(),
                'description': '',
                'icon': '',
                'models_count': len(models),
                'models': models,
            })
    
    return api_response(data={'objectives': objectives_data})


@require_http_methods(["GET"])
@handle_exceptions
def list_models(request, objective=None):
    """
    List available models, optionally filtered by objective.
    
    GET /ml/api/models/
    GET /ml/api/models/?objective=classification_objet_social
    GET /ml/api/objectives/<objective>/models/
    
    Response:
        {
            "success": true,
            "data": {
                "models": [
                    {
                        "model_id": "svm_objet_social_v1",
                        "name": "SVM Classifier",
                        "description": "...",
                        "version": "1.0.0",
                        "status": "loaded",
                        "input_schema": {...},
                        "output_classes": [...],
                        "accuracy": 0.942,
                        "model_type": "Support Vector Machine (SVM)",
                        "training_date": "2024-12-01"
                    }
                ]
            }
        }
    """
    objective_slug = objective or request.GET.get('objective')
    
    # Get models from registry
    models_data = registry.list_models(objective=objective_slug)
    
    # Enhance with full config metadata from models_impl.py
    for model_info in models_data:
        model = registry.get(model_info['model_id'])
        if model and hasattr(model, 'config'):
            config = model.config
            # Add metadata fields directly for easy access in frontend
            model_info['accuracy'] = config.metadata.get('accuracy')
            model_info['model_type'] = config.metadata.get('algorithm', 'Classification')
            model_info['training_date'] = config.metadata.get('training_date')
            model_info['training_samples'] = config.metadata.get('training_samples')
        
        # Enhance with database info if available
        try:
            db_model = MLModelConfig.objects.get(model_id=model_info['model_id'])
            model_info['is_default'] = db_model.is_default
            # Merge metrics from database
            if db_model.metrics:
                model_info['metrics'] = db_model.metrics
        except MLModelConfig.DoesNotExist:
            model_info['is_default'] = False
            model_info['metrics'] = {}
    
    return api_response(data={'models': models_data})


@require_http_methods(["GET"])
@handle_exceptions
def get_model_info(request, model_id):
    """
    Get detailed information about a specific model.
    
    GET /ml/api/models/<model_id>/
    
    Response:
        {
            "success": true,
            "data": {
                "model": {
                    "model_id": "svm_objet_social_v1",
                    "name": "SVM Classifier",
                    "description": "...",
                    "version": "1.0.0",
                    "status": "loaded",
                    "input_schema": {...},
                    "output_classes": [...],
                    "accuracy": 0.942,
                    "model_type": "Support Vector Machine (SVM)",
                    "training_date": "2024-12-01"
                }
            }
        }
    """
    model = registry.get(model_id)
    
    if not model:
        return api_response(
            success=False,
            error=f"Model '{model_id}' not found",
            status=404
        )
    
    model_info = model.get_info()
    
    # Add metadata fields directly from models_impl.py config
    if hasattr(model, 'config'):
        config = model.config
        model_info['accuracy'] = config.metadata.get('accuracy')
        model_info['model_type'] = config.metadata.get('algorithm', 'Classification')
        model_info['training_date'] = config.metadata.get('training_date')
        model_info['training_samples'] = config.metadata.get('training_samples')
    
    # Enhance with database info
    try:
        db_model = MLModelConfig.objects.get(model_id=model_id)
        model_info['is_default'] = db_model.is_default
        if db_model.metrics:
            model_info['metrics'] = db_model.metrics
        model_info['trained_at'] = db_model.trained_at.isoformat() if db_model.trained_at else None
    except MLModelConfig.DoesNotExist:
        pass
    
    return api_response(data={'model': model_info})


@require_http_methods(["GET"])
@handle_exceptions
def get_input_schema(request, model_id):
    """
    Get the input schema for a model.
    
    GET /ml/api/models/<model_id>/schema/
    
    Response:
        {
            "success": true,
            "data": {
                "schema": {
                    "titre_clean": {"type": "string", "required": true},
                    "age": {"type": "integer", "min": 0},
                    ...
                }
            }
        }
    """
    model = registry.get(model_id)
    
    if not model:
        return api_response(
            success=False,
            error=f"Model '{model_id}' not found",
            status=404
        )
    
    return api_response(data={'schema': model.config.input_schema})


# =============================================================================
# Prediction
# =============================================================================

@require_http_methods(["POST"])
@csrf_exempt
@handle_exceptions
def predict(request, model_id=None):
    """
    Make a prediction with a specified model.
    
    POST /ml/api/predict/
    POST /ml/api/models/<model_id>/predict/
    
    Request Body:
        {
            "model_id": "svm_objet_social_v1",  // Required if not in URL
            "data": {
                "titre_clean": "Association aide enfants",
                "age": 10,
                ...
            }
        }
    
    Response:
        {
            "success": true,
            "data": {
                "prediction": "Education",
                "confidence": 0.87,
                "probabilities": {"Education": 0.87, "Santé": 0.08, ...},
                "model_id": "svm_objet_social_v1",
                "model_name": "SVM Classifier",
                "latency_ms": 45.2
            }
        }
    """
    # Parse request body
    try:
        body = json.loads(request.body) if request.body else {}
    except json.JSONDecodeError:
        return api_response(
            success=False,
            error="Invalid JSON in request body",
            status=400
        )
    
    # Get model ID from URL or body
    target_model_id = model_id or body.get('model_id')
    
    if not target_model_id:
        return api_response(
            success=False,
            error="model_id is required",
            status=400
        )
    
    # Get input data
    input_data = body.get('data', {})
    
    if not input_data:
        return api_response(
            success=False,
            error="No input data provided",
            status=400
        )
    
    # Get the model
    model = registry.get(target_model_id)
    
    if not model:
        return api_response(
            success=False,
            error=f"Model '{target_model_id}' not found",
            status=404
        )
    
    # Make prediction
    try:
        result = model.safe_predict(input_data)
        
        # Log the prediction
        PredictionLog.log_prediction(
            model_id=target_model_id,
            objective=model.config.objective,
            input_data=input_data,
            result=result,
            request=request
        )
        
        return api_response(data=result.to_dict())
        
    except Exception as e:
        # Log the error
        PredictionLog.log_error(
            model_id=target_model_id,
            objective=model.config.objective,
            input_data=input_data,
            error=e,
            request=request
        )
        raise


@require_http_methods(["POST"])
@csrf_exempt
@handle_exceptions
def predict_with_form(request):
    """
    Make a prediction using form data (for backwards compatibility).
    
    POST /ml/api/predict/form/
    
    This accepts form-encoded data and a model_id field.
    """
    model_id = request.POST.get('model_id')
    
    if not model_id:
        # Try to get default model for the objective
        objective = request.POST.get('objective', 'classification_objet_social')
        model = registry.get_default_for_objective(objective)
        if not model:
            return api_response(
                success=False,
                error="No model specified and no default available",
                status=400
            )
        model_id = model.config.model_id
    
    model = registry.get(model_id)
    if not model:
        return api_response(
            success=False,
            error=f"Model '{model_id}' not found",
            status=404
        )
    
    # Convert form data to dict (excluding csrf and model_id)
    input_data = {
        key: value for key, value in request.POST.items()
        if key not in ('csrfmiddlewaretoken', 'model_id', 'objective')
    }
    
    # Make prediction
    try:
        result = model.safe_predict(input_data)
        
        PredictionLog.log_prediction(
            model_id=model_id,
            objective=model.config.objective,
            input_data=input_data,
            result=result,
            request=request
        )
        
        return api_response(data=result.to_dict())
        
    except Exception as e:
        PredictionLog.log_error(
            model_id=model_id,
            objective=model.config.objective,
            input_data=input_data,
            error=e,
            request=request
        )
        raise


# =============================================================================
# Feedback
# =============================================================================

@require_http_methods(["POST"])
@csrf_exempt
@handle_exceptions
def submit_feedback(request, prediction_id):
    """
    Submit feedback on a prediction.
    
    POST /ml/api/predictions/<prediction_id>/feedback/
    
    Request Body:
        {
            "correct": true,
            "comment": "The prediction was accurate"
        }
    """
    try:
        prediction = PredictionLog.objects.get(id=prediction_id)
    except PredictionLog.DoesNotExist:
        return api_response(
            success=False,
            error="Prediction not found",
            status=404
        )
    
    body = json.loads(request.body) if request.body else {}
    
    prediction.feedback_correct = body.get('correct')
    prediction.feedback_comment = body.get('comment', '')
    prediction.save()
    
    return api_response(data={'message': 'Feedback submitted successfully'})


# =============================================================================
# Model Status
# =============================================================================

@require_http_methods(["POST"])
@handle_exceptions
def load_model(request, model_id):
    """
    Explicitly load a model (for on-demand loading strategy).
    
    POST /ml/api/models/<model_id>/load/
    """
    model = registry.get(model_id)
    
    if not model:
        return api_response(
            success=False,
            error=f"Model '{model_id}' not found",
            status=404
        )
    
    model.ensure_loaded()
    
    return api_response(data={
        'model_id': model_id,
        'status': model.status.value,
        'loaded': model.is_loaded,
    })


@require_http_methods(["GET"])
@handle_exceptions
def get_model_status(request, model_id):
    """
    Get the loading status of a model.
    
    GET /ml/api/models/<model_id>/status/
    """
    model = registry.get(model_id)
    
    if not model:
        return api_response(
            success=False,
            error=f"Model '{model_id}' not found",
            status=404
        )
    
    return api_response(data={
        'model_id': model_id,
        'status': model.status.value,
        'loaded': model.is_loaded,
        'error': model.error,
    })
