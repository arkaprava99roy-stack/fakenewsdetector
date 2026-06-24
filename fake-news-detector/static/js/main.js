// main.js
// Handles frontend interactions, API queries, state changes, and rendering statistics.

document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const articleInput = document.getElementById("article-input");
    const wordCount = document.getElementById("word-count");
    const clearBtn = document.getElementById("clear-btn");
    const analyzeBtn = document.getElementById("analyze-btn");
    const setupWarning = document.getElementById("setup-warning");

    // Result States
    const statePlaceholder = document.getElementById("state-placeholder");
    const stateLoading = document.getElementById("state-loading");
    const stateError = document.getElementById("state-error");
    const stateSuccess = document.getElementById("state-success");
    const errorMessage = document.getElementById("error-message");

    // Result Card Elements
    const resultCard = document.getElementById("result-card");
    const resultIconBox = document.getElementById("result-icon-box");
    const resultLabel = document.getElementById("result-label");
    const resultConfidenceText = document.getElementById("result-confidence-text");
    const resultDescription = document.getElementById("result-description");

    // Probability Bars
    const probRealValue = document.getElementById("prob-real-value");
    const probRealBar = document.getElementById("prob-real-bar");
    const probFakeValue = document.getElementById("prob-fake-value");
    const probFakeBar = document.getElementById("prob-fake-bar");

    // Dashboard Metadata Elements
    const metaAccuracy = document.getElementById("meta-accuracy");
    const metaF1 = document.getElementById("meta-f1");
    const metaModelType = document.getElementById("meta-model-type");
    const metaDatasets = document.getElementById("meta-datasets");
    const metaSamples = document.getElementById("meta-samples");

    // 1. Fetch Model Metadata on load to populate dashboard
    const fetchModelMetadata = async () => {
        try {
            const response = await fetch("/api/metadata");
            const data = await response.json();

            if (data.success) {
                // If model config/weights are missing, display the warning banner
                if (!data.model_loaded) {
                    setupWarning.classList.remove("hidden");
                    analyzeBtn.disabled = true;
                    analyzeBtn.style.opacity = "0.5";
                    analyzeBtn.style.pointerEvents = "none";
                } else {
                    setupWarning.classList.add("hidden");
                }

                // If training metadata is available, render values
                if (data.metadata) {
                    const meta = data.metadata;
                    
                    // Format accuracy & F1 score to percentage
                    const accValue = typeof meta.accuracy === 'number' ? (meta.accuracy * 100).toFixed(2) + '%' : meta.accuracy;
                    const f1Value = typeof meta.f1_score === 'number' ? (meta.f1_score * 100).toFixed(2) + '%' : meta.f1_score;
                    
                    metaAccuracy.textContent = accValue;
                    metaF1.textContent = f1Value;
                    metaModelType.textContent = meta.model_type || "DistilBERT";
                    metaDatasets.textContent = `${meta.dataset_train || 'WELFake'} / ${meta.dataset_test || 'ISOT'}`;
                    metaSamples.textContent = meta.num_train_samples ? meta.num_train_samples.toLocaleString() + ' Articles' : '--';
                } else {
                    // Default values if metadata file is not found
                    console.log("Metadata config file not loaded yet.");
                }
            } else {
                console.error("Failed to fetch model metadata: ", data.error);
            }
        } catch (error) {
            console.error("Network error fetching metadata: ", error);
        }
    };

    fetchModelMetadata();

    // 2. Track editor word counts dynamically
    const updateWordCount = () => {
        const text = articleInput.value.trim();
        const words = text ? text.split(/\s+/).length : 0;
        wordCount.textContent = `${words} word${words !== 1 ? 's' : ''}`;
    };

    articleInput.addEventListener("input", updateWordCount);

    // 3. Clear button functionality
    clearBtn.addEventListener("click", () => {
        articleInput.value = "";
        updateWordCount();
        showState("placeholder");
    });

    // 4. State switcher
    const showState = (state) => {
        statePlaceholder.classList.remove("active");
        stateLoading.classList.remove("active");
        stateError.classList.remove("active");
        stateSuccess.classList.remove("active");

        if (state === "placeholder") statePlaceholder.classList.add("active");
        else if (state === "loading") stateLoading.classList.add("active");
        else if (state === "error") stateError.classList.add("active");
        else if (state === "success") stateSuccess.classList.add("active");
    };

    // 5. Submit News Text for analysis
    const analyzeText = async () => {
        const text = articleInput.value.trim();

        // Basic client-side validation
        if (!text) {
            alert("Please paste some news article text first!");
            return;
        }

        const words = text.split(/\s+/).length;
        if (words < 10) {
            alert("The news text is too short. Please provide at least 10 words for accurate predictions.");
            return;
        }

        // Switch UI to loading state
        showState("loading");

        try {
            const response = await fetch("/api/analyze", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text: text })
            });

            const result = await response.json();

            if (result.success) {
                // Populate prediction details
                const confidence = result.confidence;
                const isReal = result.prediction === 1;

                // Adjust card aesthetics based on class outcome
                if (isReal) {
                    resultCard.className = "result-card real-card";
                    resultIconBox.innerHTML = '<i class="fa-solid fa-shield-halved"></i>';
                    resultLabel.textContent = "REAL NEWS";
                    resultDescription.innerHTML = "Our deep learning model analyzed the linguistic features and verified this article as <b>genuine</b> and factual.";
                } else {
                    resultCard.className = "result-card fake-card";
                    resultIconBox.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i>';
                    resultLabel.textContent = "FAKE NEWS";
                    resultDescription.innerHTML = "Our deep learning model detected characteristics of <b>fabricated or misleading</b> content. Exercise caution!";
                }

                resultConfidenceText.textContent = `${confidence.toFixed(1)}% Confidence`;

                // Update and animate probability metrics
                const realProb = result.probabilities.real;
                const fakeProb = result.probabilities.fake;

                probRealValue.textContent = `${realProb.toFixed(1)}%`;
                probFakeValue.textContent = `${fakeProb.toFixed(1)}%`;

                // Brief timeout to trigger transition animation in DOM
                setTimeout(() => {
                    probRealBar.style.width = `${realProb}%`;
                    probFakeBar.style.width = `${fakeProb}%`;
                }, 50);

                showState("success");
            } else {
                errorMessage.textContent = result.error || "An unknown classification error occurred.";
                showState("error");
            }
        } catch (error) {
            errorMessage.textContent = "Unable to connect to the classification server. Verify Flask app is running.";
            showState("error");
            console.error("Network error during prediction: ", error);
        }
    };

    analyzeBtn.addEventListener("click", analyzeText);
});
