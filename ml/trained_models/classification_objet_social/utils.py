"""
Classification Objet Social - Utils
====================================

Utility functions for the SVM classification model.
Handles model loading, data preparation, and predictions.
"""

import os
import joblib
import numpy as np
import pandas as pd

# Get the directory where this module is located
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, 'svm_v1.joblib')

# Model singleton
_model = None


def load_model():
    """Load the trained SVM model"""
    global _model
    if _model is None:
        try:
            _model = joblib.load(MODEL_PATH)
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
    Prepare data for prediction by extracting features and handling kw_cols
    
    Args:
        data_dict: Dictionary containing the form data
    
    Returns:
        DataFrame ready for model prediction
    """
    # Base features
    base_features = {
        'titre_clean': data_dict.get('titre_clean', ''),
        'nature': data_dict.get('nature', ''),
        'groupement': data_dict.get('groupement', ''),
        'position': data_dict.get('position', ''),
        'type_voie': data_dict.get('type_voie', ''),
        'statut_commune_unite_urbaine': data_dict.get('statut_commune_unite_urbaine', ''),
        'taille_unite_urbaine': float(data_dict.get('taille_unite_urbaine', 0)),
        'age': int(data_dict.get('age', 0)),
        'days_to_publication': int(data_dict.get('days_to_publication', 0)),
        'titre_length': int(data_dict.get('titre_length', 0)),
    }
    
    # Extract kw_cols (keyword columns) if they exist
    kw_cols = {}
    for key, value in data_dict.items():
        if key.startswith('kw_'):
            kw_cols[key] = value
    
    # Merge all features
    all_features = {**base_features, **kw_cols}
    
    # Create DataFrame
    df = pd.DataFrame([all_features])
    
    return df


def make_prediction(input_data):
    """
    Make prediction using the loaded model
    
    Args:
        input_data: Feature data (dict, list, array, or dataframe)
    
    Returns:
        Dictionary with prediction result and confidence (if available)
    """
    model = get_model()
    if model is None:
        raise Exception(f"Model not loaded. Check if file exists at: {MODEL_PATH}")
    
    # Handle different input types
    if isinstance(input_data, dict):
        # Convert dictionary to DataFrame with proper feature preparation
        df = prepare_prediction_data(input_data)
    elif isinstance(input_data, pd.DataFrame):
        df = input_data
    else:
        # Assume it's array-like
        df = input_data
    
    # Make prediction
    prediction = model.predict(df)
    
    # Try to get prediction probabilities if available
    result = {
        'prediction': prediction[0],
        'confidence': None
    }
    
    if hasattr(model, 'predict_proba'):
        try:
            proba = model.predict_proba(df)
            result['confidence'] = float(np.max(proba[0]))
            result['probabilities'] = proba[0].tolist()
            # Include class labels if available
            if hasattr(model, 'classes_'):
                result['classes'] = model.classes_.tolist()
        except Exception:
            pass
    elif hasattr(model, 'decision_function'):
        try:
            decision = model.decision_function(df)
            result['decision_score'] = float(decision[0]) if len(decision.shape) == 1 else decision[0].tolist()
        except Exception:
            pass
    
    return result
