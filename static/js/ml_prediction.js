/**
 * ML Prediction Module
 * ====================
 *
 * Handles async ML predictions without page reloads.
 *
 * Features:
 * - Model listing and selection
 * - Async form submission
 * - Loading states and error handling
 * - Result display with confidence visualization
 * - Feedback submission
 *
 * Usage:
 *   // Initialize for an objective
 *   const predictor = new MLPredictor('classification_objet_social');
 *
 *   // Or auto-initialize all forms on the page
 *   MLPredictor.initAll();
 */

class MLPredictor {
  constructor(objective, options = {}) {
    this.objective = objective;
    this.options = {
      apiBase: "/ml/api",
      csrfToken: this.getCSRFToken(),
      onModelSelect: null,
      onPredictionStart: null,
      onPredictionComplete: null,
      onPredictionError: null,
      ...options,
    };

    this.currentModelId = null;
    this.models = [];
    this.isLoading = false;
    this.lastPredictionId = null;

    // Cache DOM elements
    this.elements = {
      container: document.getElementById(`prediction-form-${objective}`),
      form: document.getElementById(`prediction-form-input-${objective}`),
      modelSelect: document.getElementById(`model-select-${objective}`),
      modelInput: document.getElementById(`model-input-${objective}`),
      modelCards: document.getElementById(`model-cards-${objective}`),
      modelTabs: document.getElementById(`model-tabs-${objective}`),
      modelDescription: document.getElementById(
        `model-description-${objective}`
      ),
      submitBtn: document.getElementById(`submit-btn-${objective}`),
      resultContainer: document.getElementById(
        `prediction-result-${objective}`
      ),
      formFields: document.getElementById(`form-fields-${objective}`),
    };

    this.init();
  }

  /**
   * Initialize the predictor
   */
  async init() {
    // Load available models
    await this.loadModels();

    // Set up event listeners
    this.setupEventListeners();

    console.log(`MLPredictor initialized for objective: ${this.objective}`);
  }

  /**
   * Get CSRF token from cookie or meta tag
   */
  getCSRFToken() {
    // Try meta tag first
    const metaTag = document.querySelector('meta[name="csrf-token"]');
    if (metaTag) return metaTag.content;

    // Try cookie
    const cookies = document.cookie.split(";");
    for (let cookie of cookies) {
      const [name, value] = cookie.trim().split("=");
      if (name === "csrftoken") return value;
    }

    // Try hidden input
    const input = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (input) return input.value;

    return "";
  }

  /**
   * Load available models for this objective
   */
  async loadModels() {
    try {
      const response = await fetch(
        `${this.options.apiBase}/objectives/${this.objective}/models/`
      );
      const data = await response.json();

      if (data.success) {
        this.models = data.data.models;
        this.renderModelSelector();

        // Select default model
        const defaultModel =
          this.models.find((m) => m.is_default) || this.models[0];
        if (defaultModel) {
          this.selectModel(defaultModel.model_id);
        }
      } else {
        console.error("Failed to load models:", data.error);
        this.showSelectorError(data.error);
      }
    } catch (error) {
      console.error("Error loading models:", error);
      this.showSelectorError("Impossible de charger les modèles");
    }
  }

  /**
   * Render the model selector based on display type
   */
  renderModelSelector() {
    if (this.elements.modelSelect) {
      this.renderDropdownSelector();
    } else if (this.elements.modelCards) {
      this.renderCardSelector();
    } else if (this.elements.modelTabs) {
      this.renderTabSelector();
    }
  }

  /**
   * Render dropdown selector
   */
  renderDropdownSelector() {
    const select = this.elements.modelSelect;
    select.innerHTML = "";

    if (this.models.length === 0) {
      select.innerHTML =
        '<option value="" disabled>Aucun modèle disponible</option>';
      return;
    }

    // Add placeholder
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.disabled = true;
    placeholder.textContent = "Sélectionnez un modèle...";
    select.appendChild(placeholder);

    // Add models
    this.models.forEach((model) => {
      const option = document.createElement("option");
      option.value = model.model_id;
      option.textContent = `${model.name} (v${model.version})`;
      if (model.is_default) {
        option.textContent += " ⭐";
      }
      select.appendChild(option);
    });
  }

  /**
   * Render card-based selector
   */
  renderCardSelector() {
    const container = this.elements.modelCards;
    container.innerHTML = "";

    this.models.forEach((model) => {
      const card = document.createElement("div");
      card.className = `model-card p-4 border-2 rounded-xl cursor-pointer transition-all
                             hover:border-beige-400 hover:shadow-md
                             ${
                               model.is_default
                                 ? "border-beige-300 bg-beige-50"
                                 : "border-gray-200 bg-white"
                             }`;
      card.dataset.modelId = model.model_id;

      card.innerHTML = `
                <div class="flex items-start justify-between mb-2">
                    <h4 class="font-semibold text-gray-800">${model.name}</h4>
                    ${
                      model.is_default
                        ? '<span class="text-xs bg-beige-200 text-beige-700 px-2 py-1 rounded-full">Défaut</span>'
                        : ""
                    }
                </div>
                <p class="text-sm text-gray-600 mb-2">${
                  model.description || "Pas de description"
                }</p>
                <div class="flex items-center justify-between text-xs text-gray-500">
                    <span>v${model.version}</span>
                    ${
                      model.metrics?.accuracy
                        ? `<span class="text-green-600">Précision: ${(
                            model.metrics.accuracy * 100
                          ).toFixed(1)}%</span>`
                        : ""
                    }
                </div>
            `;

      card.addEventListener("click", () => this.selectModel(model.model_id));
      container.appendChild(card);
    });
  }

  /**
   * Render tab-based selector
   */
  renderTabSelector() {
    const container = this.elements.modelTabs;
    container.innerHTML = "";

    this.models.forEach((model) => {
      const tab = document.createElement("button");
      tab.type = "button";
      tab.className = `model-tab px-4 py-2 rounded-lg font-medium transition-all
                            text-gray-600 hover:text-beige-600 hover:bg-white`;
      tab.dataset.modelId = model.model_id;
      tab.textContent = model.name;

      tab.addEventListener("click", () => this.selectModel(model.model_id));
      container.appendChild(tab);
    });
  }

  /**
   * Select a model
   */
  selectModel(modelId) {
    this.currentModelId = modelId;
    const model = this.models.find((m) => m.model_id === modelId);

    if (!model) return;

    // Update hidden input
    if (this.elements.modelInput) {
      this.elements.modelInput.value = modelId;
    }

    // Update dropdown
    if (this.elements.modelSelect) {
      this.elements.modelSelect.value = modelId;
    }

    // Update cards
    if (this.elements.modelCards) {
      this.elements.modelCards
        .querySelectorAll(".model-card")
        .forEach((card) => {
          const isSelected = card.dataset.modelId === modelId;
          card.classList.toggle("border-beige-500", isSelected);
          card.classList.toggle("ring-2", isSelected);
          card.classList.toggle("ring-beige-300", isSelected);
        });
    }

    // Update tabs
    if (this.elements.modelTabs) {
      this.elements.modelTabs.querySelectorAll(".model-tab").forEach((tab) => {
        const isSelected = tab.dataset.modelId === modelId;
        tab.classList.toggle("bg-white", isSelected);
        tab.classList.toggle("text-beige-600", isSelected);
        tab.classList.toggle("shadow-sm", isSelected);
      });
    }

    // Show description
    this.showModelDescription(model);

    // Callback
    if (this.options.onModelSelect) {
      this.options.onModelSelect(model);
    }
  }

  /**
   * Show model description panel
   */
  showModelDescription(model) {
    if (!this.elements.modelDescription) return;

    const descContainer = this.elements.modelDescription;
    const descText = descContainer.querySelector(".model-desc-text");
    const metricsContainer = descContainer.querySelector(".model-metrics");

    if (descText) {
      descText.textContent =
        model.description || "Pas de description disponible.";
    }

    if (metricsContainer && model.metrics) {
      metricsContainer.innerHTML = Object.entries(model.metrics)
        .map(
          ([key, value]) => `
                    <span class="px-2 py-1 bg-beige-100 text-beige-700 rounded-full text-xs">
                        ${this.formatMetricName(key)}: ${
            typeof value === "number" ? (value * 100).toFixed(1) + "%" : value
          }
                    </span>
                `
        )
        .join("");
    }

    descContainer.classList.remove("hidden");
  }

  /**
   * Format metric name for display
   */
  formatMetricName(name) {
    const names = {
      accuracy: "Précision",
      precision: "Précision",
      recall: "Rappel",
      f1: "Score F1",
      f1_score: "Score F1",
      auc: "AUC",
      roc_auc: "ROC AUC",
    };
    return (
      names[name] ||
      name.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase())
    );
  }

  /**
   * Show error in selector
   */
  showSelectorError(message) {
    if (this.elements.modelSelect) {
      this.elements.modelSelect.innerHTML = `<option value="" disabled>${message}</option>`;
    }
  }

  /**
   * Set up event listeners
   */
  setupEventListeners() {
    // Form submission
    if (this.elements.form) {
      this.elements.form.addEventListener("submit", (e) =>
        this.handleSubmit(e)
      );
    }

    // Model select change
    if (this.elements.modelSelect) {
      this.elements.modelSelect.addEventListener("change", (e) => {
        this.selectModel(e.target.value);
      });
    }

    // Retry button
    if (this.elements.resultContainer) {
      const retryBtn =
        this.elements.resultContainer.querySelector(".retry-btn");
      if (retryBtn) {
        retryBtn.addEventListener("click", () => {
          this.elements.form?.dispatchEvent(new Event("submit"));
        });
      }

      // Feedback buttons
      this.elements.resultContainer
        .querySelectorAll(".feedback-btn")
        .forEach((btn) => {
          btn.addEventListener("click", () => this.handleFeedback(btn));
        });
    }
  }

  /**
   * Handle form submission
   */
  async handleSubmit(e) {
    e.preventDefault();

    if (this.isLoading) return;

    if (!this.currentModelId) {
      this.showError("Veuillez sélectionner un modèle");
      return;
    }

    // Collect form data
    const formData = new FormData(e.target);
    const inputData = {};

    formData.forEach((value, key) => {
      if (key !== "csrfmiddlewaretoken" && key !== "model_id") {
        // Try to parse numbers
        const num = parseFloat(value);
        inputData[key] = isNaN(num) ? value : num;
      }
    });

    await this.predict(inputData);
  }

  /**
   * Make a prediction
   */
  async predict(inputData) {
    this.isLoading = true;
    this.setLoadingState(true);
    this.hideResult();

    if (this.options.onPredictionStart) {
      this.options.onPredictionStart(inputData);
    }

    try {
      const response = await fetch(
        `${this.options.apiBase}/models/${this.currentModelId}/predict/`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": this.options.csrfToken,
            "X-Requested-With": "XMLHttpRequest",
          },
          body: JSON.stringify({ data: inputData }),
        }
      );

      const result = await response.json();

      if (result.success) {
        this.showResult(result.data);
        this.lastPredictionId = result.data.prediction_id;

        if (this.options.onPredictionComplete) {
          this.options.onPredictionComplete(result.data);
        }
      } else {
        this.showError(result.error || "Erreur de prédiction");

        if (this.options.onPredictionError) {
          this.options.onPredictionError(result.error);
        }
      }
    } catch (error) {
      console.error("Prediction error:", error);
      this.showError("Erreur de connexion au serveur");

      if (this.options.onPredictionError) {
        this.options.onPredictionError(error);
      }
    } finally {
      this.isLoading = false;
      this.setLoadingState(false);
    }
  }

  /**
   * Set loading state on submit button
   */
  setLoadingState(loading) {
    const btn = this.elements.submitBtn;
    if (!btn) return;

    const submitIcon = btn.querySelector(".submit-icon");
    const submitText = btn.querySelector(".submit-text");
    const loadingIcon = btn.querySelector(".loading-icon");

    if (loading) {
      btn.disabled = true;
      if (submitIcon) submitIcon.classList.add("hidden");
      if (submitText) submitText.textContent = "Prédiction en cours...";
      if (loadingIcon) loadingIcon.classList.remove("hidden");
    } else {
      btn.disabled = false;
      if (submitIcon) submitIcon.classList.remove("hidden");
      if (submitText) submitText.textContent = "Lancer la Prédiction";
      if (loadingIcon) loadingIcon.classList.add("hidden");
    }
  }

  /**
   * Show prediction result
   */
  showResult(data) {
    if (!this.elements.resultContainer) return;

    const container = this.elements.resultContainer;
    const successSection = container.querySelector(".result-success");
    const errorSection = container.querySelector(".result-error");

    // Hide error, show success
    if (errorSection) errorSection.classList.add("hidden");
    if (successSection) successSection.classList.remove("hidden");
    container.classList.remove("hidden");

    // Update prediction value
    const predictionValue = container.querySelector(".prediction-value");
    if (predictionValue) {
      predictionValue.textContent = data.prediction;
    }

    // Update confidence
    const confidenceValue = container.querySelector(".confidence-value");
    const confidenceBar = container.querySelector(".confidence-bar");

    if (data.confidence !== null && data.confidence !== undefined) {
      const confidencePercent = (data.confidence * 100).toFixed(1);

      if (confidenceValue) {
        confidenceValue.textContent = `${confidencePercent}%`;
      }
      if (confidenceBar) {
        confidenceBar.style.width = `${confidencePercent}%`;
        // Color based on confidence level
        confidenceBar.classList.remove(
          "from-red-400",
          "to-red-500",
          "from-yellow-400",
          "to-yellow-500"
        );
        if (data.confidence < 0.5) {
          confidenceBar.classList.add("from-red-400", "to-red-500");
        } else if (data.confidence < 0.7) {
          confidenceBar.classList.add("from-yellow-400", "to-yellow-500");
        }
      }
    }

    // Update model info
    const modelUsed = container.querySelector(".model-used-text");
    if (modelUsed) {
      modelUsed.textContent = `Modèle: ${data.model_name}`;
    }

    // Update latency
    const latencyBadge = container.querySelector(".latency-badge");
    if (latencyBadge) {
      latencyBadge.textContent = `${data.latency_ms.toFixed(0)} ms`;
    }

    // Update probabilities
    if (data.probabilities) {
      this.showProbabilities(data.probabilities);
    }

    // Reset feedback state
    container.querySelectorAll(".feedback-btn").forEach((btn) => {
      btn.disabled = false;
      btn.classList.remove("opacity-50");
    });
    const feedbackSubmitted = container.querySelector(".feedback-submitted");
    if (feedbackSubmitted) {
      feedbackSubmitted.classList.add("hidden");
    }

    // Scroll into view
    container.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  /**
   * Show probability distribution
   */
  showProbabilities(probabilities) {
    const container = this.elements.resultContainer?.querySelector(
      ".probabilities-section"
    );
    const list = container?.querySelector(".probabilities-list");

    if (!container || !list) return;

    // Sort by probability
    const sorted = Object.entries(probabilities).sort((a, b) => b[1] - a[1]);

    list.innerHTML = sorted
      .map(([label, prob]) => {
        const percent = (prob * 100).toFixed(1);
        return `
                <div class="flex items-center space-x-3">
                    <span class="w-24 text-sm text-gray-600 truncate">${label}</span>
                    <div class="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
                        <div class="bg-beige-400 h-full rounded-full transition-all duration-300" 
                             style="width: ${percent}%"></div>
                    </div>
                    <span class="w-12 text-sm text-gray-600 text-right">${percent}%</span>
                </div>
            `;
      })
      .join("");

    container.classList.remove("hidden");
  }

  /**
   * Show error result
   */
  showError(message) {
    if (!this.elements.resultContainer) return;

    const container = this.elements.resultContainer;
    const successSection = container.querySelector(".result-success");
    const errorSection = container.querySelector(".result-error");
    const errorMessage = container.querySelector(".error-message");

    // Hide success, show error
    if (successSection) successSection.classList.add("hidden");
    if (errorSection) errorSection.classList.remove("hidden");
    if (errorMessage) errorMessage.textContent = message;
    container.classList.remove("hidden");

    // Scroll into view
    container.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  /**
   * Hide result container
   */
  hideResult() {
    if (this.elements.resultContainer) {
      this.elements.resultContainer.classList.add("hidden");
    }
  }

  /**
   * Handle feedback submission
   */
  async handleFeedback(button) {
    if (!this.lastPredictionId) {
      console.warn("No prediction ID for feedback");
      return;
    }

    const isCorrect = button.dataset.correct === "true";

    try {
      const response = await fetch(
        `${this.options.apiBase}/predictions/${this.lastPredictionId}/feedback/`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": this.options.csrfToken,
          },
          body: JSON.stringify({ correct: isCorrect }),
        }
      );

      // Show submitted state
      const feedbackBtns =
        this.elements.resultContainer?.querySelectorAll(".feedback-btn");
      feedbackBtns?.forEach((btn) => {
        btn.disabled = true;
        btn.classList.add("opacity-50");
      });

      const feedbackSubmitted = this.elements.resultContainer?.querySelector(
        ".feedback-submitted"
      );
      if (feedbackSubmitted) {
        feedbackSubmitted.classList.remove("hidden");
      }
    } catch (error) {
      console.error("Feedback submission error:", error);
    }
  }

  /**
   * Static method to initialize all prediction forms on the page
   */
  static initAll(options = {}) {
    const forms = document.querySelectorAll("[data-prediction-form]");
    const instances = [];

    forms.forEach((form) => {
      const objective = form.dataset.objective;
      if (objective) {
        instances.push(new MLPredictor(objective, options));
      }
    });

    return instances;
  }
}

// Auto-initialize when DOM is ready
document.addEventListener("DOMContentLoaded", () => {
  // Check if auto-init is disabled
  if (document.body.dataset.mlAutoInit !== "false") {
    window.mlPredictors = MLPredictor.initAll();
  }
});

// Export for module usage
if (typeof module !== "undefined" && module.exports) {
  module.exports = MLPredictor;
}
