"""
Classification Site Web - CatBoost Views
========================================

Django views for handling CatBoost publication web predictions.
"""

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib import messages

from .forms import CatBoostPublicationWebForm
from ml.registry import registry  # Use the registry to get your model


def prediction_form_view(request):
    """Display CatBoost prediction form"""
    form = CatBoostPublicationWebForm()
    return render(request, "ml/components/prediction_form.html", {"form": form})


@require_http_methods(["POST"])
def predict_view(request):
    """
    Handle CatBoost prediction requests from the form
    Accepts both regular form submissions and AJAX requests
    """
    form = CatBoostPublicationWebForm(request.POST)
    if form.is_valid():
        try:
            # Get cleaned data from form
            data = form.cleaned_data

            # Get the CatBoost model from the registry
            model = registry.get("catboost_publication_web_v1")
            if not model:
                raise Exception("CatBoost model not found or not registered.")

            # Prepare input and make prediction
            input_df = model.prepare_input(data)
            result = model.predict(input_df)

            # AJAX request
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return JsonResponse(
                    {
                        "success": True,
                        "prediction": str(result.prediction),
                        "confidence": result.confidence,
                        "probabilities": result.probabilities,
                        "classes": model.config.output_classes,
                    }
                )
            else:
                # Regular form submission
                messages.success(request, f"Prédiction réussie: {result.prediction}")
                request.session["last_prediction"] = {
                    "prediction": str(result.prediction),
                    "confidence": result.confidence,
                    "data": data,
                }
                return redirect("catboost_activity_dashboard")
        except Exception as e:
            error_message = f"Erreur lors de la prédiction: {str(e)}"
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return JsonResponse(
                    {"success": False, "error": error_message}, status=500
                )
            else:
                messages.error(request, error_message)
                return render(
                    request, "ml/components/prediction_form.html", {"form": form}
                )
    else:
        # Form validation errors
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"success": False, "errors": form.errors}, status=400)
        else:
            messages.error(request, "Veuillez corriger les erreurs du formulaire.")
            return render(request, "ml/components/prediction_form.html", {"form": form})


def activity_dashboard_view(request):
    """
    Main view for the CatBoost activity dashboard with prediction form
    """
    form = CatBoostPublicationWebForm()
    last_prediction = request.session.get("last_prediction", None)
    if last_prediction:
        del request.session["last_prediction"]
    context = {
        "form": form,
        "last_prediction": last_prediction,
    }
    return render(request, "ml/components/prediction_form.html", context)
