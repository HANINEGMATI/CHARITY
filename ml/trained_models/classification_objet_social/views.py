"""
Classification Objet Social - Views
====================================

Django views for handling classification predictions.
"""

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib import messages

from .forms import PredictionForm
from .utils import make_prediction


def prediction_form_view(request):
    """Display prediction form in the activity dashboard"""
    form = PredictionForm()
    return render(request, 'core/activityDashboard.html', {'form': form})


@require_http_methods(["POST"])
def predict_view(request):
    """
    Handle prediction requests from the form
    Accepts both regular form submissions and AJAX requests
    """
    form = PredictionForm(request.POST)
    
    if form.is_valid():
        try:
            # Get cleaned data from form
            data = form.cleaned_data
            
            # Convert form data to dictionary
            prediction_data = {
                'titre_clean': data['titre_clean'],
                'nature': data['nature'],
                'groupement': data['groupement'],
                'position': data['position'],
                'type_voie': data['type_voie'],
                'statut_commune_unite_urbaine': data['statut_commune_unite_urbaine'],
                'taille_unite_urbaine': data['taille_unite_urbaine'],
                'age': data['age'],
                'days_to_publication': data['days_to_publication'],
                'titre_length': data['titre_length'],
            }
            
            # Make prediction
            result = make_prediction(prediction_data)
            
            # Check if it's an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'prediction': str(result['prediction']),
                    'confidence': result.get('confidence'),
                    'decision_score': result.get('decision_score'),
                    'probabilities': result.get('probabilities'),
                    'classes': result.get('classes'),
                })
            else:
                # Regular form submission - redirect with message
                messages.success(
                    request,
                    f"Prédiction réussie: {result['prediction']}"
                )
                
                # Store result in session for display
                request.session['last_prediction'] = {
                    'prediction': str(result['prediction']),
                    'confidence': result.get('confidence'),
                    'data': prediction_data
                }
                
                return redirect('activity_dashboard')
        
        except Exception as e:
            error_message = f"Erreur lors de la prédiction: {str(e)}"
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': error_message
                }, status=500)
            else:
                messages.error(request, error_message)
                return render(request, 'core/activityDashboard.html', {'form': form})
    
    else:
        # Form validation errors
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'errors': form.errors
            }, status=400)
        else:
            messages.error(request, "Veuillez corriger les erreurs du formulaire.")
            return render(request, 'core/activityDashboard.html', {'form': form})


def activity_dashboard_view(request):
    """
    Main view for the activity dashboard with prediction form
    """
    form = PredictionForm()
    
    # Get last prediction from session if it exists
    last_prediction = request.session.get('last_prediction', None)
    
    # Clear the session after retrieving
    if last_prediction:
        del request.session['last_prediction']
    
    context = {
        'form': form,
        'last_prediction': last_prediction,
    }
    
    return render(request, 'core/activityDashboard.html', context)
