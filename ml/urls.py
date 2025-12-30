from django.urls import path
from . import views
from . import api
from ml.trained_models.classification_site_web import view as catboost_views

app_name = "ml"

urlpatterns = [
    # Legacy views (backwards compatibility)
    path("predict/", views.predict_view, name="predict"),
    path("dashboard/", views.activity_dashboard_view, name="activity_dashboard"),
    path(
        "catboost_publication_web/",
        catboost_views.prediction_form_view,
        name="catboost_publication_web_form",
    ),
    path(
        "catboost_publication_web/predict/",
        catboost_views.predict_view,
        name="catboost_publication_web_predict",
    ),
    path(
        "catboost_publication_web/dashboard/",
        catboost_views.activity_dashboard_view,
        name="catboost_activity_dashboard",
    ),
    # API endpoints for async operations
    # Objectives
    path("api/objectives/", api.list_objectives, name="api_objectives"),
    path(
        "api/objectives/<str:objective>/models/",
        api.list_models,
        name="api_objective_models",
    ),
    # Models
    path("api/models/", api.list_models, name="api_models"),
    path("api/models/<str:model_id>/", api.get_model_info, name="api_model_info"),
    path(
        "api/models/<str:model_id>/schema/",
        api.get_input_schema,
        name="api_model_schema",
    ),
    path(
        "api/models/<str:model_id>/status/",
        api.get_model_status,
        name="api_model_status",
    ),
    path("api/models/<str:model_id>/load/", api.load_model, name="api_model_load"),
    path("api/models/<str:model_id>/predict/", api.predict, name="api_model_predict"),
    # Predictions
    path("api/predict/", api.predict, name="api_predict"),
    path("api/predict/form/", api.predict_with_form, name="api_predict_form"),
    path(
        "api/predictions/<int:prediction_id>/feedback/",
        api.submit_feedback,
        name="api_feedback",
    ),
]
