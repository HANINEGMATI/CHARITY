from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='landingPage'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/models-config/', views.get_models_config, name='models_config'),
]
