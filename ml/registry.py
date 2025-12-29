"""
ML Model Registry System
========================

A centralized registry for managing multiple ML models per objective.
This provides a clean abstraction for model loading, selection, and prediction.

Architecture:
- BaseMLModel: Abstract base class for all models
- ModelRegistry: Singleton registry for model registration and retrieval
- ModelConfig: Configuration dataclass for model metadata

Usage:
    from ml.registry import registry, BaseMLModel, ModelConfig
    
    class MyModel(BaseMLModel):
        config = ModelConfig(
            model_id="my_model_v1",
            name="My Classification Model",
            objective="classification_objet_social",
            description="Classifies charity objectives",
            version="1.0.0",
        )
        
        def load(self):
            self._model = joblib.load(self.config.model_path)
        
        def predict(self, data):
            return self._model.predict(data)
    
    # Register the model
    registry.register(MyModel)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Type
from enum import Enum
import threading
import logging
import time

logger = logging.getLogger(__name__)


class ModelStatus(Enum):
    """Model loading status"""
    NOT_LOADED = "not_loaded"
    LOADING = "loading"
    LOADED = "loaded"
    ERROR = "error"


class LoadStrategy(Enum):
    """Model loading strategy"""
    LAZY = "lazy"        # Load on first prediction
    EAGER = "eager"      # Load on registration
    ON_DEMAND = "on_demand"  # Load when explicitly requested


@dataclass
class ModelConfig:
    """
    Configuration for an ML model.
    
    Attributes:
        model_id: Unique identifier for the model
        name: Human-readable name
        objective: The objective this model belongs to
        description: Detailed description of what the model does
        version: Model version string
        model_path: Path to the serialized model file
        input_schema: Dict describing expected input fields
        output_classes: List of possible output classes
        load_strategy: When to load the model
        cache_predictions: Whether to cache prediction results
        metadata: Additional model metadata (accuracy, training date, etc.)
    """
    model_id: str
    name: str
    objective: str
    description: str
    version: str = "1.0.0"
    model_path: Optional[str] = None
    input_schema: Dict[str, Any] = field(default_factory=dict)
    output_classes: List[str] = field(default_factory=list)
    load_strategy: LoadStrategy = LoadStrategy.LAZY
    cache_predictions: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass 
class PredictionResult:
    """
    Standardized prediction result.
    
    Attributes:
        prediction: The predicted class/value
        confidence: Confidence score (0-1)
        probabilities: Probability distribution across classes
        model_id: ID of model that made prediction
        model_name: Name of model that made prediction
        latency_ms: Time taken for prediction in milliseconds
        metadata: Additional prediction metadata
    """
    prediction: Any
    confidence: Optional[float] = None
    probabilities: Optional[Dict[str, float]] = None
    model_id: str = ""
    model_name: str = ""
    latency_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            'prediction': str(self.prediction),
            'confidence': self.confidence,
            'probabilities': self.probabilities,
            'model_id': self.model_id,
            'model_name': self.model_name,
            'latency_ms': round(self.latency_ms, 2),
            'metadata': self.metadata,
        }


class BaseMLModel(ABC):
    """
    Abstract base class for all ML models.
    
    Subclasses must implement:
        - config: ModelConfig instance
        - load(): Load the model into memory
        - predict(data): Make predictions
        - prepare_input(data): Prepare input data for prediction
    """
    
    config: ModelConfig
    
    def __init__(self):
        self._model = None
        self._status = ModelStatus.NOT_LOADED
        self._error: Optional[str] = None
        self._lock = threading.Lock()
        self._load_time: Optional[float] = None
    
    @property
    def status(self) -> ModelStatus:
        return self._status
    
    @property
    def is_loaded(self) -> bool:
        return self._status == ModelStatus.LOADED
    
    @property
    def error(self) -> Optional[str]:
        return self._error
    
    @abstractmethod
    def load(self) -> None:
        """Load the model into memory. Called once."""
        pass
    
    @abstractmethod
    def predict(self, data: Dict[str, Any]) -> PredictionResult:
        """
        Make a prediction with the model.
        
        Args:
            data: Input data dictionary
            
        Returns:
            PredictionResult with prediction and confidence
        """
        pass
    
    def prepare_input(self, data: Dict[str, Any]) -> Any:
        """
        Prepare input data for the model.
        Override this to customize input preprocessing.
        
        Args:
            data: Raw input data dictionary
            
        Returns:
            Prepared data ready for model.predict()
        """
        return data
    
    def ensure_loaded(self) -> None:
        """Ensure the model is loaded, loading it if necessary."""
        if self._status == ModelStatus.LOADED:
            return
        
        with self._lock:
            # Double-check after acquiring lock
            if self._status == ModelStatus.LOADED:
                return
            
            self._status = ModelStatus.LOADING
            try:
                start = time.time()
                self.load()
                self._load_time = time.time() - start
                self._status = ModelStatus.LOADED
                logger.info(f"Model {self.config.model_id} loaded in {self._load_time:.2f}s")
            except Exception as e:
                self._status = ModelStatus.ERROR
                self._error = str(e)
                logger.error(f"Failed to load model {self.config.model_id}: {e}")
                raise
    
    def safe_predict(self, data: Dict[str, Any]) -> PredictionResult:
        """
        Thread-safe prediction with automatic loading.
        
        Args:
            data: Input data dictionary
            
        Returns:
            PredictionResult
        """
        self.ensure_loaded()
        
        start = time.time()
        prepared_data = self.prepare_input(data)
        result = self.predict(prepared_data)
        result.latency_ms = (time.time() - start) * 1000
        result.model_id = self.config.model_id
        result.model_name = self.config.name
        
        return result
    
    def get_info(self) -> Dict[str, Any]:
        """Get model information for API responses."""
        return {
            'model_id': self.config.model_id,
            'name': self.config.name,
            'description': self.config.description,
            'version': self.config.version,
            'objective': self.config.objective,
            'status': self._status.value,
            'error': self._error,
            'input_schema': self.config.input_schema,
            'output_classes': self.config.output_classes,
            'metadata': self.config.metadata,
        }


class ModelRegistry:
    """
    Singleton registry for managing ML models.
    
    Provides:
        - Model registration and discovery
        - Objective-based model grouping
        - Thread-safe model access
        - Lazy/eager loading strategies
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._models = {}  # Dict[str, BaseMLModel]
                    cls._instance._objectives = {}  # Dict[str, List[str]]
        return cls._instance
    
    def register(self, model_class: Type[BaseMLModel]) -> BaseMLModel:
        """
        Register a model class with the registry.
        
        Args:
            model_class: The model class to register
            
        Returns:
            The instantiated model
        """
        instance = model_class()
        model_id = instance.config.model_id
        objective = instance.config.objective
        
        if model_id in self._models:
            logger.warning(f"Model {model_id} already registered, replacing")
        
        self._models[model_id] = instance
        
        # Group by objective
        if objective not in self._objectives:
            self._objectives[objective] = []
        if model_id not in self._objectives[objective]:
            self._objectives[objective].append(model_id)
        
        # Handle eager loading
        if instance.config.load_strategy == LoadStrategy.EAGER:
            try:
                instance.ensure_loaded()
            except Exception as e:
                logger.error(f"Eager loading failed for {model_id}: {e}")
        
        logger.info(f"Registered model: {model_id} for objective: {objective}")
        return instance
    
    def get(self, model_id: str) -> Optional[BaseMLModel]:
        """Get a model by ID."""
        return self._models.get(model_id)
    
    def get_for_objective(self, objective: str) -> List[BaseMLModel]:
        """Get all models for an objective."""
        model_ids = self._objectives.get(objective, [])
        return [self._models[mid] for mid in model_ids if mid in self._models]
    
    def list_objectives(self) -> List[str]:
        """List all registered objectives."""
        return list(self._objectives.keys())
    
    def list_models(self, objective: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List all models, optionally filtered by objective.
        
        Args:
            objective: Optional objective to filter by
            
        Returns:
            List of model info dictionaries
        """
        if objective:
            models = self.get_for_objective(objective)
        else:
            models = list(self._models.values())
        
        return [m.get_info() for m in models]
    
    def predict(self, model_id: str, data: Dict[str, Any]) -> PredictionResult:
        """
        Make a prediction using a specific model.
        
        Args:
            model_id: The model to use
            data: Input data
            
        Returns:
            PredictionResult
            
        Raises:
            ValueError: If model not found
        """
        model = self.get(model_id)
        if not model:
            raise ValueError(f"Model not found: {model_id}")
        
        return model.safe_predict(data)
    
    def get_default_for_objective(self, objective: str) -> Optional[BaseMLModel]:
        """Get the default (first registered) model for an objective."""
        models = self.get_for_objective(objective)
        return models[0] if models else None
    
    def unregister(self, model_id: str) -> bool:
        """Unregister a model."""
        if model_id not in self._models:
            return False
        
        model = self._models.pop(model_id)
        objective = model.config.objective
        
        if objective in self._objectives:
            self._objectives[objective] = [
                mid for mid in self._objectives[objective] 
                if mid != model_id
            ]
        
        return True
    
    def clear(self) -> None:
        """Clear all registered models (useful for testing)."""
        self._models.clear()
        self._objectives.clear()


# Global registry instance
registry = ModelRegistry()


# Decorator for easy model registration
def register_model(cls: Type[BaseMLModel]) -> Type[BaseMLModel]:
    """
    Decorator to register a model class.
    
    Usage:
        @register_model
        class MyModel(BaseMLModel):
            ...
    """
    registry.register(cls)
    return cls
