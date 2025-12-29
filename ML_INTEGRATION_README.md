# ML Prediction Integration - Documentation

## Overview

This integration adds SVM model prediction capabilities to the activity dashboard.

## Files Created/Modified

### 1. **ml/forms.py** (NEW)

Django form with all required fields for predictions:

- `titre_clean`: Text input for association title
- `nature`: Choice field (Association, Fondation, Autre)
- `groupement`: Choice field (Oui, Non)
- `position`: Choice field (Locale, Régionale, Nationale, Internationale)
- `type_voie`: Text input for street type
- `statut_commune_unite_urbaine`: Choice field (Urbaine, Rurale)
- `taille_unite_urbaine`: Integer field for urban unit size
- `age`: Integer field for association age
- `days_to_publication`: Integer field
- `titre_length`: Integer field (auto-calculated from titre_clean)

### 2. **ml/utils.py** (MODIFIED)

Enhanced with:

- `prepare_prediction_data()`: Converts form data to proper format
- Updated `make_prediction()`: Now handles dict input and returns detailed results including confidence scores

### 3. **ml/views.py** (MODIFIED)

Three new views:

- `prediction_form_view()`: Display form in dashboard
- `predict_view()`: Handle POST requests with predictions
- `activity_dashboard_view()`: Main dashboard view with form and results

### 4. **ml/urls.py** (NEW)

URL patterns:

- `/ml/predict/`: POST endpoint for predictions
- `/ml/dashboard/`: Activity dashboard view

### 5. **config/urls.py** (MODIFIED)

Added ml app URLs: `path('ml/', include('ml.urls'))`

### 6. **templates/core/activityDashboard.html** (MODIFIED)

- Added collapsible prediction form with Tailwind CSS styling
- Displays prediction results
- JavaScript for form toggle and auto-calculation

## Usage

### 1. Access the Dashboard

Navigate to: `/ml/dashboard/`

### 2. Make a Prediction

1. Click "Lancer une Prédiction" button
2. Fill in the form fields
3. Click "Faire la Prédiction"
4. View results displayed at the top of the form

### 3. Programmatic Usage

```python
from ml.utils import make_prediction

# Prepare your data
data = {
    "titre_clean": "association caritative pour enfants",
    "nature": "Association",
    "groupement": "Non",
    "position": "Locale",
    "type_voie": "Rue",
    "statut_commune_unite_urbaine": "Urbaine",
    "taille_unite_urbaine": 120000,
    "age": 10,
    "days_to_publication": 3,
    "titre_length": 38,
    # Add kw_cols if needed: "kw_enfant": 1, "kw_education": 0, etc.
}

# Make prediction
result = make_prediction(data)
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result.get('confidence')}")
```

## API Endpoints

### POST /ml/predict/

Make a prediction using form data.

**Form Data:**

- All fields from `PredictionForm`

**Response (AJAX):**

```json
{
  "success": true,
  "prediction": "Category_Name",
  "confidence": 0.85,
  "probabilities": [0.15, 0.85]
}
```

**Response (Regular):**
Redirects to dashboard with message and session data.

## Model Requirements

The SVM model at `ml/classificationObjetSocial.joblib` should:

- Accept the feature structure defined in the data dict
- Be a scikit-learn compatible model
- Optionally implement `predict_proba()` or `decision_function()`

## Features

✅ Form validation
✅ Auto-calculation of titre*length
✅ Error handling
✅ Confidence scores (if model supports)
✅ AJAX support
✅ Session-based result display
✅ Responsive Tailwind CSS design
✅ Keyword columns (kw*\*) support

## Testing

To test the integration:

```bash
# Run Django development server
python manage.py runserver

# Visit http://localhost:8000/ml/dashboard/
```

## Troubleshooting

**Model not loading:**

- Check that `ml/classificationObjetSocial.joblib` exists
- Verify the model was trained with compatible scikit-learn version

**Form errors:**

- Check Django messages for validation errors
- Ensure all required fields are filled

**Prediction errors:**

- Check console logs for detailed error messages
- Verify model expects the provided feature structure
