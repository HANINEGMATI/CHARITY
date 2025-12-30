"""
ML Model Implementations
========================

This module contains concrete implementations of ML models using the registry system.
Each model class extends BaseMLModel and implements the required methods.

To add a new model:
1. Create a class extending BaseMLModel
2. Define the config with ModelConfig
3. Implement load() and predict() methods
4. Use @register_model decorator or call registry.register()
"""

import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional

from django.conf import settings
from catboost import CatBoostClassifier

from .registry import (
    BaseMLModel,
    ModelConfig,
    PredictionResult,
    LoadStrategy,
    register_model,
    registry,
)


def get_model_path(filename: str, subdir: str = None) -> str:
    """Get absolute path to a model file in the ml/trained_models directory."""
    # Get the directory where this module is located
    ml_dir = os.path.dirname(os.path.abspath(__file__))
    if subdir:
        return os.path.join(ml_dir, "trained_models", subdir, filename)
    return os.path.join(ml_dir, "trained_models", filename)


# =============================================================================
# Classification Objet Social - SVM Model
# =============================================================================


@register_model
class SVMObjetSocialClassifier(BaseMLModel):
    """
    SVM classifier for predicting charity objective categories.

    This is the existing model migrated to the new registry system.
    """

    config = ModelConfig(
        model_id="svm_objet_social_v1",
        name="SVM Classification",
        objective="classification_objet_social",
        description="Classifie les associations selon leur objet social en utilisant un modèle SVM. "
        "Ce modèle analyse le titre et les caractéristiques de l'association pour "
        "prédire sa catégorie d'activité principale.",
        version="1.0.0",
        model_path=get_model_path("svm_v1.joblib", "classification_objet_social"),
        load_strategy=LoadStrategy.LAZY,
        input_schema={
            "titre_clean": {
                "type": "string",
                "required": True,
                "description": "Titre nettoyé de l'association",
            },
            "nature": {
                "type": "string",
                "required": True,
                "choices": ["A", "B", "D", "G", "I", "R", "S", "U"],
                "description": "Nature juridique (A=Association, B=Reconnue utilité publique, etc.)",
            },
            "groupement": {
                "type": "string",
                "required": True,
                "choices": ["F", "S", "U"],
                "description": "Type de groupement (F=Fédération, S=Simple, U=Union)",
            },
            "position": {
                "type": "string",
                "required": True,
                "choices": ["A", "D", "S"],
                "description": "Position (A=Autre, D=Déclaration, S=Siège)",
            },
            "type_voie": {
                "type": "string",
                "required": True,
                "description": "Type de voie (Rue, Avenue, etc.)",
            },
            "statut_commune_unite_urbaine": {
                "type": "string",
                "required": True,
                "choices": ["B", "C", "H", "I"],
                "description": "Statut commune (B=Banlieue, C=Centre, H=Hors, I=Isolée)",
            },
            "taille_unite_urbaine": {
                "type": "string",
                "required": True,
                "choices": [
                    "0.0",
                    "1.0",
                    "2.0",
                    "3.0",
                    "4.0",
                    "5.0",
                    "6.0",
                    "7.0",
                    "8.0",
                ],
                "description": "Catégorie de taille d'unité urbaine (0-8)",
            },
            "age": {
                "type": "integer",
                "required": True,
                "min": 0,
                "description": "Âge de l'association en années",
            },
            "days_to_publication": {
                "type": "integer",
                "required": True,
                "min": 0,
                "description": "Jours jusqu'à publication",
            },
        },
        output_classes=[
            "Action sociale",
            "Culture",
            "Éducation",
            "Environnement",
            "Santé",
            "Sport",
            "Autre",
        ],
        metadata={
            "accuracy": 0.942,
            "training_date": "2024-12-01",
            "training_samples": 156000,
            "algorithm": "Support Vector Machine (SVM)",
        },
    )

    def load(self) -> None:
        """Load the SVM model from the joblib file."""
        if not os.path.exists(self.config.model_path):
            raise FileNotFoundError(f"Model file not found: {self.config.model_path}")
        self._model = joblib.load(self.config.model_path)

    def prepare_input(self, data: Dict[str, Any]) -> pd.DataFrame:
        """
        Prepare input data for the SVM model.

        Converts the input dictionary to a DataFrame with the expected features.
        """
        # Base features
        features = {
            "titre_clean": str(data.get("titre_clean", "")),
            "nature": str(data.get("nature", "")),
            "groupement": str(data.get("groupement", "")),
            "position": str(data.get("position", "")),
            "type_voie": str(data.get("type_voie", "")),
            "statut_commune_unite_urbaine": str(
                data.get("statut_commune_unite_urbaine", "")
            ),
            "taille_unite_urbaine": float(data.get("taille_unite_urbaine", 0)),
            "age": int(data.get("age", 0)),
            "days_to_publication": int(data.get("days_to_publication", 0)),
        }

        # Calculate titre_length if not provided
        titre_length = data.get("titre_length")
        if titre_length is None or titre_length == "":
            titre_length = len(features["titre_clean"])
        features["titre_length"] = int(titre_length)

        # Handle keyword columns (kw_*)
        for key, value in data.items():
            if key.startswith("kw_"):
                features[key] = value

        return pd.DataFrame([features])

    def predict(self, data: pd.DataFrame) -> PredictionResult:
        """Make prediction using the SVM model."""
        prediction = self._model.predict(data)

        result = PredictionResult(
            prediction=prediction[0],
        )

        # Get probabilities if available
        if hasattr(self._model, "predict_proba"):
            try:
                proba = self._model.predict_proba(data)
                result.confidence = float(np.max(proba[0]))

                # Create probability dict with class labels
                if hasattr(self._model, "classes_"):
                    result.probabilities = {
                        str(cls): float(p)
                        for cls, p in zip(self._model.classes_, proba[0])
                    }
            except Exception:
                pass
        elif hasattr(self._model, "decision_function"):
            try:
                decision = self._model.decision_function(data)
                # Convert decision function to pseudo-probability
                result.metadata["decision_score"] = (
                    float(decision[0])
                    if len(decision.shape) == 1
                    else decision[0].tolist()
                )
            except Exception:
                pass

        return result


@register_model
class CatBoostPublicationWebClassifier(BaseMLModel):
    config = ModelConfig(
        model_id="catboost_publication_web_v1",
        name="CatBoost Publication Web",
        objective="adoption_numerique",
        description="Prédire la probabilité qu'une association dispose d'un site web publié en fonction de l'Ancienneté  ,la Localisation géographique et le Domaine d'activité.",
        version="1.0.0",
        model_path=get_model_path(
            "catboost_publication_web.cbm", "classification_site_web"
        ),
        load_strategy=LoadStrategy.LAZY,
        input_schema={
            "Age_Association": {"type": "float", "required": True},
            "dep_code_numeric": {"type": "int", "required": True},
            "reg_code_numeric": {"type": "int", "required": True},
            "code_objet_parent_numeric": {"type": "int", "required": True},
            "nom_objet_social": {"type": "string", "required": True},
        },
        output_classes=[0, 1],  # adapte selon ta cible
        metadata={
            "algorithm": "CatBoost",
        },
    )

    def load(self):
        self._model = CatBoostClassifier()
        self._model.load_model(self.config.model_path)

    def prepare_input(self, data):
        # Adapter selon tes features et preprocessing
        features = {
            "Age_Association": float(data["Age_Association"]),
            "dep_code_numeric": int(data["dep_code_numeric"]),
            "reg_code_numeric": int(data["reg_code_numeric"]),
            "code_objet_parent_numeric": int(data["code_objet_parent_numeric"]),
            "nom_objet_social": str(data["nom_objet_social"]),
        }
        import pandas as pd

        return pd.DataFrame([features])

    def predict(self, data):
        pred = self._model.predict(data)
        proba = self._model.predict_proba(data)
        return PredictionResult(
            prediction=int(pred[0]),
            confidence=float(max(proba[0])),
            probabilities={str(i): float(p) for i, p in enumerate(proba[0])},
        )


# =============================================================================
# Example: Alternative Random Forest Model (Template)
# =============================================================================

# Uncomment and modify this template to add additional models

# @register_model
# class RandomForestObjetSocialClassifier(BaseMLModel):
#     """
#     Random Forest classifier as an alternative model for the same objective.
#     """
#
#     config = ModelConfig(
#         model_id='rf_objet_social_v1',
#         name='Random Forest Classification',
#         objective='classification_objet_social',
#         description='Alternative classifier using Random Forest algorithm. '
#                     'Better at handling non-linear relationships in the data.',
#         version='1.0.0',
#         model_path=get_model_path('rf_objet_social.joblib'),
#         load_strategy=LoadStrategy.LAZY,
#         input_schema={...},  # Same as SVM
#         output_classes=[...],  # Same as SVM
#         metadata={
#             'accuracy': 0.938,
#             'algorithm': 'Random Forest',
#         }
#     )
#
#     def load(self) -> None:
#         self._model = joblib.load(self.config.model_path)
#
#     def prepare_input(self, data: Dict[str, Any]) -> pd.DataFrame:
#         # Same preparation as SVM
#         ...
#
#     def predict(self, data: pd.DataFrame) -> PredictionResult:
#         # Similar to SVM
#         ...


# =============================================================================
# Example: Deep Learning Model (Template)
# =============================================================================

# @register_model
# class TransformerObjetSocialClassifier(BaseMLModel):
#     """
#     Transformer-based classifier for text-heavy predictions.
#     Uses pre-trained French language model.
#     """
#
#     config = ModelConfig(
#         model_id='transformer_objet_social_v1',
#         name='Transformer NLP Classification',
#         objective='classification_objet_social',
#         description='Deep learning model based on CamemBERT. '
#                     'Best accuracy for text-based classification.',
#         version='1.0.0',
#         model_path=get_model_path('transformer_objet_social/'),
#         load_strategy=LoadStrategy.ON_DEMAND,  # Heavy model, load explicitly
#         metadata={
#             'accuracy': 0.961,
#             'algorithm': 'CamemBERT Fine-tuned',
#             'gpu_recommended': True,
#         }
#     )
#
#     def load(self) -> None:
#         from transformers import AutoModelForSequenceClassification, AutoTokenizer
#         self._tokenizer = AutoTokenizer.from_pretrained(self.config.model_path)
#         self._model = AutoModelForSequenceClassification.from_pretrained(self.config.model_path)
#
#     def prepare_input(self, data: Dict[str, Any]) -> str:
#         return data.get('titre_clean', '')
#
#     def predict(self, text: str) -> PredictionResult:
#         inputs = self._tokenizer(text, return_tensors='pt', truncation=True)
#         outputs = self._model(**inputs)
#         ...


# =============================================================================
# Helper function to get legacy model (backwards compatibility)
# =============================================================================


def get_legacy_model():
    """
    Get the default SVM model for backwards compatibility with existing code.

    Usage:
        from ml.models_impl import get_legacy_model
        model = get_legacy_model()
        result = model.safe_predict(data)
    """
    return registry.get("svm_objet_social_v1")


def make_prediction_legacy(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Legacy prediction function for backwards compatibility.

    Maintains the same interface as the old utils.make_prediction function.
    """
    model = get_legacy_model()
    if model is None:
        raise Exception("Model not loaded")

    result = model.safe_predict(input_data)

    return {
        "prediction": result.prediction,
        "confidence": result.confidence,
        "probabilities": (
            list(result.probabilities.values()) if result.probabilities else None
        ),
        "decision_score": result.metadata.get("decision_score"),
    }
