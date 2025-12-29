"""
Test script for ML prediction integration
Run this from Django shell: python manage.py shell < test_prediction.py
"""

from ml.utils import make_prediction

# Test data matching your structure
test_data = {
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
}

print("=" * 50)
print("Testing ML Prediction Integration")
print("=" * 50)

try:
    print("\n1. Testing model loading...")
    from ml.utils import model
    if model is not None:
        print("✓ Model loaded successfully")
        print(f"  Model type: {type(model).__name__}")
    else:
        print("✗ Model failed to load")
        exit(1)

    print("\n2. Testing prediction with sample data...")
    result = make_prediction(test_data)
    print("✓ Prediction successful!")
    print(f"  Prediction: {result['prediction']}")
    
    if result.get('confidence'):
        print(f"  Confidence: {result['confidence']:.2%}")
    
    if result.get('probabilities'):
        print(f"  Probabilities: {result['probabilities']}")
    
    if result.get('decision_score'):
        print(f"  Decision score: {result['decision_score']}")

    print("\n3. Testing data preparation...")
    from ml.utils import prepare_prediction_data
    df = prepare_prediction_data(test_data)
    print("✓ Data preparation successful!")
    print(f"  DataFrame shape: {df.shape}")
    print(f"  Columns: {list(df.columns)}")

    print("\n" + "=" * 50)
    print("All tests passed! ✓")
    print("=" * 50)

except Exception as e:
    print(f"\n✗ Error occurred: {str(e)}")
    import traceback
    traceback.print_exc()
    exit(1)
