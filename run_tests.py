"""
Test script for CharityAI Platform
"""
from django.test import Client
import json

def run_tests():
    c = Client()
    print('='*60)
    print('Testing CharityAI Platform')
    print('='*60)

    # Test 1: Landing page
    print('\n1. Testing Landing Page...')
    response = c.get('/')
    status = 'OK' if response.status_code == 200 else 'FAIL'
    print(f'   Status: {response.status_code} {status}')

    # Test 2: Dashboard page
    print('\n2. Testing Dashboard Page...')
    response = c.get('/dashboard/')
    status = 'OK' if response.status_code == 200 else 'FAIL'
    print(f'   Status: {response.status_code} {status}')

    # Test 3: List objectives API
    print('\n3. Testing List Objectives API...')
    response = c.get('/ml/api/objectives/')
    data = response.json()
    status = 'OK' if response.status_code == 200 else 'FAIL'
    print(f'   Status: {response.status_code} {status}')
    if data.get('success'):
        objectives = data['data']['objectives']
        print(f'   Objectives found: {len(objectives)}')

    # Test 4: List models for objective
    print('\n4. Testing Models for classification_objet_social...')
    response = c.get('/ml/api/objectives/classification_objet_social/models/')
    data = response.json()
    status = 'OK' if response.status_code == 200 else 'FAIL'
    print(f'   Status: {response.status_code} {status}')
    if data.get('success'):
        models = data['data']['models']
        print(f'   Models found: {len(models)}')
        for m in models:
            print(f'     - {m["model_id"]}: {m["name"]}')

    # Test 5: Get model info
    print('\n5. Testing Model Info API...')
    response = c.get('/ml/api/models/svm_objet_social_v1/')
    data = response.json()
    status = 'OK' if response.status_code == 200 else 'FAIL'
    print(f'   Status: {response.status_code} {status}')

    # Test 6: Prediction
    print('\n6. Testing Prediction API...')
    prediction_data = {
        'model_id': 'svm_objet_social_v1',
        'data': {
            'titre_clean': 'Association sportive de football',
            'nature': 'S',
            'groupement': 'S',
            'position': 'S',
            'type_voie': 'Rue',
            'statut_commune_unite_urbaine': 'C',
            'taille_unite_urbaine': '5.0',
            'age': 10,
            'days_to_publication': 30
        }
    }
    response = c.post('/ml/api/predict/', json.dumps(prediction_data), content_type='application/json')
    data = response.json()
    status = 'OK' if response.status_code == 200 else 'FAIL'
    print(f'   Status: {response.status_code} {status}')
    if data.get('success'):
        print(f'   Prediction: {data["data"]["prediction"]}')

    print('\n' + '='*60)
    print('All tests completed!')
    print('='*60)

if __name__ == '__main__':
    run_tests()
