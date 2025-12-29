# ML Architecture Documentation

## Overview

This document describes the multi-model ML architecture for the CharityAI platform. The system supports:

- **Multiple objectives** (e.g., classification, prediction, analysis)
- **Multiple models per objective** (e.g., SVM, Random Forest, Transformer)
- **Async predictions** without page reloads
- **Model selection UI** (dropdown, cards, or tabs)
- **Performance tracking** with prediction logging

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           Frontend (Browser)                             │
├─────────────────────────────────────────────────────────────────────────┤
│  Django Templates              │        JavaScript                       │
│  ┌─────────────────────────┐   │   ┌──────────────────────────────┐     │
│  │ activityDashboard.html  │   │   │ ml_prediction.js             │     │
│  │   └─ model_selector     │◄──┼──►│   - MLPredictor class        │     │
│  │   └─ prediction_form    │   │   │   - Async fetch              │     │
│  │   └─ prediction_result  │   │   │   - UI state management      │     │
│  │   └─ loading_states     │   │   │   - Error handling           │     │
│  └─────────────────────────┘   │   └──────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                              ▼ JSON API (fetch)
                                     │
┌─────────────────────────────────────────────────────────────────────────┐
│                           Backend (Django)                               │
├─────────────────────────────────────────────────────────────────────────┤
│  API Layer (ml/api.py)         │      Model Registry (ml/registry.py)   │
│  ┌─────────────────────────┐   │   ┌──────────────────────────────┐     │
│  │ /api/objectives/        │   │   │ ModelRegistry (Singleton)    │     │
│  │ /api/models/            │──►│   │   - register(model_class)    │     │
│  │ /api/models/<id>/       │   │   │   - get(model_id)            │     │
│  │ /api/predict/           │   │   │   - list_models(objective)   │     │
│  │ /api/feedback/          │   │   │   - predict(model_id, data)  │     │
│  └─────────────────────────┘   │   └──────────────────────────────┘     │
│           │                    │              │                          │
│           ▼                    │              ▼                          │
│  Database Models (ml/models.py)│   ML Models (ml/models_impl.py)        │
│  ┌─────────────────────────┐   │   ┌──────────────────────────────┐     │
│  │ Objective               │   │   │ SVMObjetSocialClassifier     │     │
│  │ MLModelConfig           │   │   │   extends BaseMLModel        │     │
│  │ PredictionLog           │   │   │   @register_model            │     │
│  └─────────────────────────┘   │   │                              │     │
│                                │   │ (Future models...)           │     │
│                                │   └──────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                              ▼ joblib.load()
                                     │
┌─────────────────────────────────────────────────────────────────────────┐
│                        ML Model Files (.joblib)                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │ ml/classificationObjetSocial.joblib                             │    │
│  │ ml/rf_objet_social.joblib (future)                              │    │
│  │ ml/transformer_objet_social/ (future)                           │    │
│  └─────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### 1. Model Registry (`ml/registry.py`)

The central component for managing ML models.

```python
from ml.registry import registry, BaseMLModel, ModelConfig, register_model

# Define a new model
@register_model
class MyModel(BaseMLModel):
    config = ModelConfig(
        model_id='my_model_v1',
        name='My Model',
        objective='my_objective',
        description='Description here',
        version='1.0.0',
    )

    def load(self):
        self._model = joblib.load(self.config.model_path)

    def predict(self, data):
        return PredictionResult(prediction=self._model.predict(data))

# Use the registry
models = registry.list_models(objective='classification_objet_social')
result = registry.predict('my_model_v1', input_data)
```

**Key Classes:**

- `ModelConfig`: Configuration dataclass with metadata
- `BaseMLModel`: Abstract base class for all models
- `PredictionResult`: Standardized prediction output
- `ModelRegistry`: Singleton for model management
- `@register_model`: Decorator for auto-registration

**Loading Strategies:**

- `LAZY`: Load on first prediction (default, saves memory)
- `EAGER`: Load on startup (fast first response)
- `ON_DEMAND`: Load when explicitly requested (for heavy models)

### 2. Database Models (`ml/models.py`)

Persist configuration and track predictions.

```python
# Objectives group related models
objective = Objective.objects.create(
    slug='classification_objet_social',
    name='Classification Objet Social',
)

# MLModelConfig stores model metadata
config = MLModelConfig.objects.create(
    objective=objective,
    model_id='svm_objet_social_v1',
    name='SVM Classification',
    metrics={'accuracy': 0.942},
)

# PredictionLog tracks all predictions
PredictionLog.log_prediction(
    model_id='svm_objet_social_v1',
    objective='classification_objet_social',
    input_data={...},
    result=prediction_result,
    request=request,
)
```

### 3. API Endpoints (`ml/api.py`)

RESTful API for frontend communication.

| Endpoint                             | Method | Description                     |
| ------------------------------------ | ------ | ------------------------------- |
| `/ml/api/objectives/`                | GET    | List all objectives with models |
| `/ml/api/models/`                    | GET    | List all models                 |
| `/ml/api/models/<id>/`               | GET    | Get model details               |
| `/ml/api/models/<id>/predict/`       | POST   | Make prediction                 |
| `/ml/api/models/<id>/status/`        | GET    | Check load status               |
| `/ml/api/predictions/<id>/feedback/` | POST   | Submit feedback                 |

**Response Format:**

```json
{
    "success": true,
    "data": {
        "prediction": "Education",
        "confidence": 0.87,
        "probabilities": {"Education": 0.87, ...},
        "model_id": "svm_objet_social_v1",
        "latency_ms": 45.2
    }
}
```

### 4. Template Components

Reusable UI components in `templates/ml/components/`:

#### Model Selector (`model_selector.html`)

```django
{% include 'ml/components/model_selector.html' with
    objective='classification_objet_social'
    display='dropdown' %}
```

- `display`: 'dropdown' | 'cards' | 'tabs'
- Shows model descriptions and metrics

#### Prediction Result (`prediction_result.html`)

```django
{% include 'ml/components/prediction_result.html' with
    show_probabilities=True
    show_feedback=True %}
```

- Animated confidence bar
- Probability distribution
- Feedback buttons

#### Loading States (`loading_states.html`)

```django
{% include 'ml/components/loading_states.html' with
    type='spinner'
    message='Prédiction en cours...' %}
```

- Types: 'spinner' | 'skeleton' | 'progress' | 'overlay' | 'dots'

### 5. JavaScript Module (`static/js/ml_prediction.js`)

Client-side prediction handling.

```javascript
// Initialize for an objective
const predictor = new MLPredictor("classification_objet_social", {
  onPredictionComplete: (result) => console.log(result),
  onPredictionError: (error) => console.error(error),
});

// Or auto-initialize all forms
document.addEventListener("DOMContentLoaded", () => {
  window.mlPredictors = MLPredictor.initAll();
});
```

**Features:**

- Automatic model loading
- Form data collection
- Loading states
- Error handling
- Feedback submission

---

## Async Prediction Flow

```
User clicks "Predict"
        │
        ▼
MLPredictor.handleSubmit()
        │
        ├── Validate model selected
        ├── Collect form data
        ├── Set loading state
        │
        ▼
fetch('/ml/api/models/{id}/predict/', {
    method: 'POST',
    body: JSON.stringify({ data: inputData })
})
        │
        ▼
Django API View (api.predict)
        │
        ├── Parse request body
        ├── Get model from registry
        ├── model.safe_predict(data)
        │   ├── ensure_loaded()
        │   ├── prepare_input()
        │   └── predict()
        ├── Log prediction
        │
        ▼
JsonResponse({
    success: true,
    data: { prediction, confidence, ... }
})
        │
        ▼
MLPredictor.showResult()
        │
        ├── Update prediction display
        ├── Animate confidence bar
        ├── Show probabilities
        └── Enable feedback buttons
```

---

## Adding a New Model

### Step 1: Create Model File

```bash
# Place your trained model in ml/
cp your_model.joblib ml/my_new_model.joblib
```

### Step 2: Implement Model Class

In `ml/models_impl.py`:

```python
@register_model
class MyNewClassifier(BaseMLModel):
    config = ModelConfig(
        model_id='my_new_model_v1',
        name='My New Model',
        objective='classification_objet_social',  # Same objective = appears in selector
        description='A better model using XYZ algorithm',
        version='1.0.0',
        model_path=get_model_path('my_new_model.joblib'),
        metadata={'accuracy': 0.95},
    )

    def load(self):
        self._model = joblib.load(self.config.model_path)

    def prepare_input(self, data):
        # Transform input dict to model format
        return pd.DataFrame([data])

    def predict(self, df):
        prediction = self._model.predict(df)
        proba = self._model.predict_proba(df)

        return PredictionResult(
            prediction=prediction[0],
            confidence=float(np.max(proba[0])),
        )
```

### Step 3: Optional - Add Database Config

```python
# In Django shell or migration
from ml.models import Objective, MLModelConfig

objective = Objective.objects.get(slug='classification_objet_social')
MLModelConfig.objects.create(
    objective=objective,
    model_id='my_new_model_v1',
    name='My New Model',
    is_default=False,  # Set True to make it the default
    metrics={'accuracy': 0.95},
)
```

### Step 4: Restart Server

```bash
docker-compose restart web
```

The new model will automatically appear in the selector!

---

## Adding a New Objective

### Step 1: Create Objective

```python
from ml.models import Objective

Objective.objects.create(
    slug='prediction_subvention',
    name='Prédiction de Subvention',
    description='Prédit l\'éligibilité aux subventions',
    icon='💰',
)
```

### Step 2: Create Models for Objective

```python
@register_model
class SubventionPredictor(BaseMLModel):
    config = ModelConfig(
        model_id='subvention_predictor_v1',
        name='Prédicteur de Subvention',
        objective='prediction_subvention',  # New objective
        ...
    )
```

### Step 3: Create Dashboard Page

```django
<!-- templates/core/subventionDashboard.html -->
{% extends 'layouts/base.html' %}

{% block content %}
<div class="container">
    {% include 'ml/components/prediction_form.html' with
        objective='prediction_subvention'
        form=form %}
</div>
{% endblock %}
```

---

## Performance Considerations

### Model Loading

| Strategy  | Startup Time | First Request | Memory |
| --------- | ------------ | ------------- | ------ |
| LAZY      | Fast         | Slower        | Low    |
| EAGER     | Slower       | Fast          | Higher |
| ON_DEMAND | Fast         | Slowest\*     | Lowest |

\*ON_DEMAND requires explicit `/load/` call before prediction.

### Docker Recommendations

```dockerfile
# Pre-load models in Docker for production
ENV ML_PRELOAD_MODELS=true
```

```python
# In settings.py
ML_PRELOAD_MODELS = os.environ.get('ML_PRELOAD_MODELS', 'false').lower() == 'true'

# In apps.py
if settings.ML_PRELOAD_MODELS:
    for model in registry.list_models():
        registry.get(model['model_id']).ensure_loaded()
```

### Caching

For expensive predictions, consider:

```python
from django.core.cache import cache

def predict_with_cache(model_id, data):
    cache_key = f"prediction:{model_id}:{hash(str(data))}"
    result = cache.get(cache_key)

    if result is None:
        result = registry.predict(model_id, data)
        cache.set(cache_key, result, timeout=3600)

    return result
```

---

## UI/UX Best Practices

### 1. Model Selection

- **Default selection**: Always pre-select the default/best model
- **Clear descriptions**: Show what each model does differently
- **Metrics display**: Show accuracy/performance to build trust

### 2. Loading States

- **Instant feedback**: Show spinner immediately on submit
- **Disable form**: Prevent double-submission
- **Progress indication**: For longer predictions, show progress

### 3. Results Display

- **Confidence visualization**: Color-coded bar (green > 80%, yellow > 50%, red < 50%)
- **Probability breakdown**: Show all classes, not just top prediction
- **Latency info**: Show how long the prediction took

### 4. Error Handling

- **Clear messages**: Explain what went wrong
- **Retry button**: Allow easy retry without re-entering data
- **Fallback**: If model fails, suggest alternative model

### 5. Feedback Collection

- **Simple buttons**: Yes/No for quick feedback
- **Optional comments**: For detailed feedback
- **Confirmation**: Show that feedback was recorded

---

## File Structure Summary

```
ml/
├── __init__.py
├── admin.py              # Django admin configuration
├── api.py                # REST API views
├── apps.py               # App config with model loading
├── forms.py              # Django forms
├── models.py             # Database models
├── models_impl.py        # ML model implementations
├── registry.py           # Model registry system
├── urls.py               # URL routing
├── utils.py              # Legacy utilities (backwards compat)
├── views.py              # Template views
└── classificationObjetSocial.joblib

templates/ml/components/
├── loading_states.html   # Loading indicators
├── model_selector.html   # Model selection UI
├── prediction_form.html  # Complete prediction form
└── prediction_result.html # Result display

static/js/
└── ml_prediction.js      # Client-side prediction handler
```

---

## Migration Checklist

When migrating from the old system:

- [ ] Database migrations: `python manage.py makemigrations ml && python manage.py migrate`
- [ ] Create initial Objective: Add via admin or migration
- [ ] Create MLModelConfig: Add via admin or migration
- [ ] Update templates: Include new components
- [ ] Add JavaScript: Include ml_prediction.js in base template
- [ ] Test predictions: Verify both old and new APIs work
- [ ] Monitor logs: Check PredictionLog for issues
