from django.contrib import admin
from django.utils.html import format_html
from .models import Objective, MLModelConfig, PredictionLog


@admin.register(Objective)
class ObjectiveAdmin(admin.ModelAdmin):
    """Admin configuration for Objectives."""
    
    list_display = ['name', 'slug', 'is_active', 'models_count', 'order', 'updated_at']
    list_filter = ['is_active']
    list_editable = ['is_active', 'order']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['order', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description')
        }),
        ('Display', {
            'fields': ('icon', 'order', 'is_active')
        }),
    )
    
    def models_count(self, obj):
        count = obj.ml_models.filter(is_active=True).count()
        return format_html(
            '<span style="color: {};">{}</span>',
            '#22c55e' if count > 0 else '#ef4444',
            count
        )
    models_count.short_description = 'Models'


@admin.register(MLModelConfig)
class MLModelConfigAdmin(admin.ModelAdmin):
    """Admin configuration for ML Model Configurations."""
    
    list_display = [
        'name', 'model_id', 'objective', 'model_type', 
        'version', 'is_default', 'is_active', 'accuracy_display'
    ]
    list_filter = ['objective', 'model_type', 'is_active', 'is_default', 'load_strategy']
    list_editable = ['is_active', 'is_default']
    search_fields = ['name', 'model_id', 'description']
    ordering = ['objective', '-is_default', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('objective', 'model_id', 'name', 'description')
        }),
        ('Model Details', {
            'fields': ('model_type', 'version', 'model_path', 'load_strategy')
        }),
        ('Schema & Output', {
            'fields': ('input_schema', 'output_classes'),
            'classes': ('collapse',)
        }),
        ('Metrics', {
            'fields': ('metrics', 'trained_at'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'is_default')
        }),
    )
    
    def accuracy_display(self, obj):
        accuracy = obj.metrics.get('accuracy')
        if accuracy is not None:
            color = '#22c55e' if accuracy > 0.9 else '#eab308' if accuracy > 0.7 else '#ef4444'
            return format_html(
                '<span style="color: {}; font-weight: bold;">{:.1%}</span>',
                color, accuracy
            )
        return '-'
    accuracy_display.short_description = 'Accuracy'


@admin.register(PredictionLog)
class PredictionLogAdmin(admin.ModelAdmin):
    """Admin configuration for Prediction Logs."""
    
    list_display = [
        'id', 'model_id', 'prediction_short', 'confidence_display',
        'status', 'latency_display', 'feedback_display', 'created_at'
    ]
    list_filter = ['status', 'model_id', 'objective', 'feedback_correct', 'created_at']
    search_fields = ['prediction', 'model_id', 'objective']
    ordering = ['-created_at']
    readonly_fields = [
        'model_config', 'model_id', 'objective', 'input_data', 'prediction',
        'confidence', 'probabilities', 'status', 'error_message', 'latency_ms',
        'user', 'session_key', 'ip_address', 'created_at'
    ]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Prediction', {
            'fields': ('model_id', 'objective', 'model_config', 'prediction', 'confidence')
        }),
        ('Input/Output', {
            'fields': ('input_data', 'probabilities'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('status', 'error_message', 'latency_ms')
        }),
        ('User Info', {
            'fields': ('user', 'session_key', 'ip_address'),
            'classes': ('collapse',)
        }),
        ('Feedback', {
            'fields': ('feedback_correct', 'feedback_comment')
        }),
    )
    
    def prediction_short(self, obj):
        return obj.prediction[:30] + '...' if len(obj.prediction) > 30 else obj.prediction
    prediction_short.short_description = 'Prediction'
    
    def confidence_display(self, obj):
        if obj.confidence is not None:
            color = '#22c55e' if obj.confidence > 0.8 else '#eab308' if obj.confidence > 0.5 else '#ef4444'
            return format_html(
                '<span style="color: {};">{:.1%}</span>',
                color, obj.confidence
            )
        return '-'
    confidence_display.short_description = 'Confidence'
    
    def latency_display(self, obj):
        if obj.latency_ms is not None:
            color = '#22c55e' if obj.latency_ms < 100 else '#eab308' if obj.latency_ms < 500 else '#ef4444'
            return format_html(
                '<span style="color: {};">{:.0f}ms</span>',
                color, obj.latency_ms
            )
        return '-'
    latency_display.short_description = 'Latency'
    
    def feedback_display(self, obj):
        if obj.feedback_correct is True:
            return format_html('<span style="color: #22c55e;">✓ Correct</span>')
        elif obj.feedback_correct is False:
            return format_html('<span style="color: #ef4444;">✗ Incorrect</span>')
        return '-'
    feedback_display.short_description = 'Feedback'
    
    def has_add_permission(self, request):
        return False  # Logs are created automatically
    
    def has_change_permission(self, request, obj=None):
        # Only allow editing feedback fields
        return True
