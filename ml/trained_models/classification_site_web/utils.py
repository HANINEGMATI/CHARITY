"""
Classification Site Web - CatBoost Utils
========================================

Utility functions for the CatBoost publication web model.
Handles model loading, data preparation, and predictions.
"""

import os
import pandas as pd
from catboost import CatBoostClassifier

# Get the directory where this module is located
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, "catboost_publication_web.cbm")

_model = None


def load_model():
    """Load the trained CatBoost model"""
    global _model
    if _model is None:
        try:
            _model = CatBoostClassifier()
            _model.load_model(MODEL_PATH)
        except Exception as e:
            print(f"Error loading model from {MODEL_PATH}: {e}")
            return None
    return _model


def get_model():
    """Get the loaded model (loads if not already loaded)"""
    global _model
    if _model is None:
        load_model()
    return _model


def prepare_prediction_data(data_dict):
    """
    Prepare data for prediction by extracting features
    Args:
        data_dict: Dictionary containing the form data
    Returns:
        DataFrame ready for model prediction
    """
    features = {
        "Age_Association": float(data_dict.get("Age_Association", 0)),
        "dep_code_numeric": int(data_dict.get("dep_code_numeric", 0)),
        "reg_code_numeric": int(data_dict.get("reg_code_numeric", 0)),
        "code_objet_parent_numeric": int(data_dict.get("code_objet_parent_numeric", 0)),
        "nom_objet_social": str(data_dict.get("nom_objet_social", "Autre")),
    }
    df = pd.DataFrame([features])
    return df


def make_prediction(input_data):
    """
    Make prediction using the loaded CatBoost model
    Args:
        input_data: Feature data (dict or dataframe)
    Returns:
        Dictionary with prediction result and confidence (if available)
    """
    model = get_model()
    if model is None:
        raise Exception(f"Model not loaded. Check if file exists at: {MODEL_PATH}")

    if isinstance(input_data, dict):
        df = prepare_prediction_data(input_data)
    elif isinstance(input_data, pd.DataFrame):
        df = input_data
    else:
        df = input_data

    prediction = model.predict(df)
    proba = model.predict_proba(df)

    result = {
        "prediction": int(prediction[0]),
        "confidence": float(max(proba[0])),
        "probabilities": proba[0].tolist(),
        "classes": list(model.classes_) if hasattr(model, "classes_") else [0, 1],
    }
    return result
