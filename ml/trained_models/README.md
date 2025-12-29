# ML Trained Models Directory

This directory contains organized ML model files for the CharityAI platform.

## Directory Structure

```
trained_models/
├── classification_objet_social/     # Objective: Classify charity types
│   ├── svm_v1.joblib               # SVM classifier (current default)
│   ├── rf_v1.joblib                # Random Forest (alternative)
│   └── README.md                   # Model documentation
│
├── prediction_subvention/           # Objective: Grant eligibility
│   ├── xgboost_v1.joblib           # XGBoost predictor
│   └── README.md
│
├── analysis_digital/                # Objective: Digital adoption analysis
│   ├── clustering_v1.joblib        # Clustering model
│   └── README.md
│
└── README.md                        # This file
```

## Adding a New Model

### 1. Place the Model File

```bash
# Copy your trained model to the appropriate objective folder
cp your_model.joblib ml/trained_models/<objective>/<model_name>_v1.joblib
```

### 2. Register in `models_impl.py`

```python
from ml.registry import BaseMLModel, ModelConfig, register_model

@register_model
class YourNewModel(BaseMLModel):
    config = ModelConfig(
        model_id='your_model_v1',
        name='Your Model Name',
        objective='your_objective',
        description='What this model does',
        version='1.0.0',
        model_path=get_model_path('trained_models/your_objective/your_model_v1.joblib'),
    )

    def load(self):
        self._model = joblib.load(self.config.model_path)

    def predict(self, data):
        # Your prediction logic
        pass
```

### 3. Restart the Server

```bash
docker-compose restart web
```

## Naming Convention

- **Model files**: `<algorithm>_v<version>.joblib`
  - Examples: `svm_v1.joblib`, `rf_v2.joblib`, `xgboost_v1.joblib`
- **Model IDs**: `<algorithm>_<objective>_v<version>`
  - Examples: `svm_objet_social_v1`, `rf_objet_social_v1`

## Model Metadata

Each model should include metadata in its config:

- `accuracy`: Model accuracy on test set
- `training_date`: When the model was trained
- `training_samples`: Number of samples used
- `algorithm`: Algorithm name
