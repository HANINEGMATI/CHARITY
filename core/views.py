from django.shortcuts import render
from django.http import JsonResponse

from ml.trained_models.classification_objet_social.forms import PredictionForm
from ml.registry import registry


def landing(request):
    return render(request, 'core/landingPage.html')


def get_models_config(request):
    """
    API endpoint to get all model configurations from models_impl.py.
    Returns model metadata including precision, type, and training date.
    """
    objective = request.GET.get('objective', None)
    
    models_data = registry.list_models(objective=objective)
    
    # Enhance with full config info
    enhanced_models = []
    for model_info in models_data:
        model = registry.get(model_info['model_id'])
        if model:
            config = model.config
            enhanced_models.append({
                'model_id': config.model_id,
                'name': config.name,
                'description': config.description,
                'version': config.version,
                'objective': config.objective,
                'model_type': config.metadata.get('algorithm', 'Classification'),
                'accuracy': config.metadata.get('accuracy'),
                'training_date': config.metadata.get('training_date'),
                'training_samples': config.metadata.get('training_samples'),
                'input_schema': config.input_schema,
                'output_classes': config.output_classes,
                'status': model.status.value if hasattr(model, 'status') else 'ready',
            })
    
    return JsonResponse({
        'success': True,
        'data': {'models': enhanced_models}
    })


def dashboard(request):
    """
    Unified dashboard view with objective switching.
    Provides the prediction form and model metadata for the classification model.
    """
    # Get the form for classification_objet_social
    form = PredictionForm()
    
    # Get all available models from registry
    all_models = []
    for objective_slug in registry.list_objectives():
        models = registry.list_models(objective=objective_slug)
        for model_info in models:
            model = registry.get(model_info['model_id'])
            if model:
                config = model.config
                all_models.append({
                    'model_id': config.model_id,
                    'name': config.name,
                    'description': config.description,
                    'version': config.version,
                    'objective': config.objective,
                    'model_type': config.metadata.get('algorithm', 'Classification'),
                    'accuracy': config.metadata.get('accuracy'),
                    'training_date': config.metadata.get('training_date'),
                    'training_samples': config.metadata.get('training_samples'),
                    'input_schema': config.input_schema,
                    'output_classes': config.output_classes,
                })
    
    # Get model info from registry for default model
    model = registry.get('svm_objet_social_v1')
    model_info = model.get_info() if model else None
    
    # Get last prediction from session if exists
    last_prediction = request.session.pop('last_prediction', None)
    
    context = {
        'form': form,
        'model_info': model_info,
        'all_models': all_models,
        'last_prediction': last_prediction,
    }
    
    return render(request, 'core/analysisDashboard.html', context)