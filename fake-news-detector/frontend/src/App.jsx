import React, { useState, useEffect } from "react";

function App() {
    // Application States
    const [inputText, setInputText] = useState("");
    const [analysisState, setAnalysisState] = useState("placeholder"); // placeholder | loading | success | error
    const [errorMsg, setErrorMsg] = useState("");
    const [result, setResult] = useState(null);
    const [metadata, setMetadata] = useState(null);
    const [modelLoaded, setModelLoaded] = useState(false);

    // Fetch model training metadata on startup
    useEffect(() => {
        const getMetadata = async () => {
            try {
                const response = await fetch("/api/metadata");
                const data = await response.json();
                
                if (data.success) {
                    setModelLoaded(data.model_loaded);
                    if (data.metadata) {
                        setMetadata(data.metadata);
                    }
                } else {
                    console.error("Metadata fetch failed:", data.error);
                }
            } catch (err) {
                console.error("Error communicating with API metadata:", err);
            }
        };
        getMetadata();
    }, []);

    // Calculate words dynamically
    const wordCount = inputText.trim() ? inputText.trim().split(/\s+/).length : 0;

    // Reset editor and output panel
    const handleClear = () => {
        setInputText("");
        setAnalysisState("placeholder");
        setResult(null);
    };

    // Analyze news article
    const handleAnalyze = async () => {
        if (!inputText.trim()) {
            alert("Please paste some news article text first!");
            return;
        }

        if (wordCount < 10) {
            alert("The article text is too short. Please provide at least 10 words for accurate classification.");
            return;
        }

        // Trigger loading state and scanning animation
        setAnalysisState("loading");

        try {
            const response = await fetch("/api/analyze", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text: inputText })
            });

            const data = await response.json();

            if (data.success) {
                setResult(data);
                setAnalysisState("success");
            } else {
                setErrorMsg(data.error || "An unknown classification error occurred.");
                setAnalysisState("error");
            }
        } catch (err) {
            setErrorMsg("Unable to connect to the classification server. Please ensure the Flask app is running.");
            setAnalysisState("error");
            console.error("Prediction API error:", err);
        }
    };

    // Format metrics values
    const formatPercent = (val) => {
        if (typeof val === "number") {
            return (val * 100).toFixed(2) + "%";
        }
        return val || "--";
    };

    return (
        <div className="app-container">
            {/* Background Decorative Nebulas */}
            <div className="orb orb-1"></div>
            <div className="orb orb-2"></div>

            {/* Header */}
            <header className="header">
                <div className="logo">
                    <i className="fa-solid fa-brain-circuit brain-icon"></i>
                    <span className="logo-text">Verifier<span class="highlight">AI</span></span>
                </div>
                <div className="badge">
                    <span className="badge-dot" style={{ backgroundColor: modelLoaded ? "#00f2fe" : "#ff0055", boxShadow: modelLoaded ? "0 0 10px #00f2fe" : "0 0 10px #ff0055" }}></span>
                    {modelLoaded ? "Transformer Model Live" : "Offline (Needs Setup)"}
                </div>
            </header>

            {/* Main Content */}
            <main class="main-content">
                {/* Hero Title Section */}
                <section className="hero-section">
                    <h1 className="title">🔍 Fake News Detector</h1>
                    <p className="subtitle">A state-of-the-art Transformer-based Deep Learning web application to verify news article authenticity in real-time.</p>
                </section>

                {/* Warning Card (Shown if model not trained yet) */}
                {!modelLoaded && (
                    <div id="setup-warning" className="setup-warning-card">
                        <div className="warning-icon-box">
                            <i className="fa-solid fa-triangle-exclamation"></i>
                        </div>
                        <div className="warning-details">
                            <h3>Model Setup Required</h3>
                            <p>It looks like the model weights have not been trained yet. To activate the detector, run the following commands in your workspace terminal:</p>
                            <div className="code-steps">
                                <code>python prepare_data.py</code>
                                <code>python train.py</code>
                            </div>
                            <p className="warning-tip"><i class="fa-solid fa-lightbulb"></i> Tip: Run <code>python generate_mock_data.py</code> first to generate mock files for quick local training.</p>
                        </div>
                    </div>
                )}

                {/* Asymmetric Workspace Grid */}
                <div className="workspace-grid">
                    {/* Text Area Panel */}
                    <div className={`panel input-panel ${analysisState === "loading" ? "scanning" : ""}`}>
                        <div className="panel-header">
                            <h3><i className="fa-solid fa-align-left icon-spacer"></i> Article Text</h3>
                            <span className="word-counter">{wordCount} word{wordCount !== 1 ? "s" : ""}</span>
                        </div>
                        <div className="panel-body" style={{ position: "relative" }}>
                            <textarea 
                                value={inputText}
                                onChange={(e) => setInputText(e.target.value)}
                                placeholder="Paste the full body text of the news article here (minimum 10 words)..."
                                disabled={analysisState === "loading"}
                            />
                            <div className="scan-line-overlay"></div>
                        </div>
                        <div className="panel-footer">
                            <button onClick={handleClear} className="secondary-btn" disabled={analysisState === "loading"}>
                                <i className="fa-solid fa-trash-can"></i> Clear
                            </button>
                            <button onClick={handleAnalyze} className="primary-btn" disabled={!modelLoaded || analysisState === "loading"}>
                                <i className="fa-solid fa-wand-magic-sparkles"></i> Verify Article
                            </button>
                        </div>
                    </div>

                    {/* Result Output Panel */}
                    <div className="panel result-panel">
                        <div className="panel-header">
                            <h3><i className="fa-solid fa-chart-bar icon-spacer"></i> Analysis Results</h3>
                        </div>
                        <div className="panel-body result-container">
                            {/* Placeholder State */}
                            {analysisState === "placeholder" && (
                                <div className="result-state active">
                                    <i className="fa-solid fa-fingerprint placeholder-icon"></i>
                                    <p className="state-title">Ready for Verification</p>
                                    <p className="state-desc">Input a news article in the editor and click "Verify Article" to perform deep learning semantic analysis.</p>
                                </div>
                            )}

                            {/* Loading State */}
                            {analysisState === "loading" && (
                                <div className="result-state active">
                                    <div className="pulse-ring">
                                        <i className="fa-solid fa-brain pulsing-brain"></i>
                                    </div>
                                    <p className="state-title">Analyzing News Text</p>
                                    <p className="state-desc">DistilBERT is tokenizing text layers and mapping context vectors...</p>
                                </div>
                            )}

                            {/* Error State */}
                            {analysisState === "error" && (
                                <div className="result-state active">
                                    <i className="fa-solid fa-circle-exclamation error-icon"></i>
                                    <p className="state-title">Analysis Failed</p>
                                    <p className="state-desc">{errorMsg}</p>
                                </div>
                            )}

                            {/* Success / Result State */}
                            {analysisState === "success" && result && (
                                <div className="result-state active">
                                    {/* Glassmorphic Prediction Card */}
                                    <div className={`result-card ${result.prediction === 1 ? "real-card" : "fake-card"}`}>
                                        <div className="card-top">
                                            <div className="icon-box">
                                                {result.prediction === 1 ? (
                                                    <i className="fa-solid fa-shield-halved"></i>
                                                ) : (
                                                    <i className="fa-solid fa-triangle-exclamation"></i>
                                                )}
                                            </div>
                                            <div>
                                                <h2>{result.prediction_label} NEWS</h2>
                                                <p className="result-confidence-text">{result.confidence.toFixed(1)}% Confidence</p>
                                            </div>
                                        </div>
                                        <div className="card-body">
                                            <p>
                                                {result.prediction === 1 ? (
                                                    "Our deep learning model analyzed the linguistic features and verified this article as genuine and factual."
                                                ) : (
                                                    "Our deep learning model detected characteristics of fabricated or misleading content. Exercise caution!"
                                                )}
                                            </p>
                                        </div>
                                    </div>

                                    {/* Confidence Gauge Bars */}
                                    <div className="metrics-breakdown">
                                        <h4>Classification Probabilities</h4>
                                        <div className="prob-group">
                                            <div className="prob-labels">
                                                <span>Genuine News</span>
                                                <span>{result.probabilities.real.toFixed(1)}%</span>
                                            </div>
                                            <div className="progress-track">
                                                <div className="progress-bar real-bar" style={{ width: `${result.probabilities.real}%` }}></div>
                                            </div>
                                        </div>

                                        <div className="prob-group">
                                            <div className="prob-labels">
                                                <span>Misleading / Fabricated</span>
                                                <span>{result.probabilities.fake.toFixed(1)}%</span>
                                            </div>
                                            <div className="progress-track">
                                                <div className="progress-bar fake-bar" style={{ width: `${result.probabilities.fake}%` }}></div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>

                {/* Model Performance Dashboard */}
                <section className="dashboard-section">
                    <div className="section-title-wrapper">
                        <h2><i className="fa-solid fa-sliders icon-spacer"></i> Model Dashboard</h2>
                        <p>Performance metrics and parameters generated during the training phase on the evaluation set.</p>
                    </div>
                    
                    <div className="metrics-grid">
                        {/* Accuracy Card */}
                        <div className="metric-card">
                            <div className="metric-icon"><i className="fa-solid fa-bullseye"></i></div>
                            <div className="metric-info">
                                <span className="metric-label">Testing Accuracy</span>
                                <h3 className="metric-value">{metadata ? formatPercent(metadata.accuracy) : "--"}</h3>
                            </div>
                        </div>

                        {/* F1 Score Card */}
                        <div className="metric-card">
                            <div className="metric-icon"><i className="fa-solid fa-chart-line"></i></div>
                            <div className="metric-info">
                                <span className="metric-label">F1-Score</span>
                                <h3 className="metric-value">{metadata ? formatPercent(metadata.f1_score) : "--"}</h3>
                            </div>
                        </div>

                        {/* Model Type Card */}
                        <div className="metric-card">
                            <div className="metric-icon"><i className="fa-solid fa-server"></i></div>
                            <div className="metric-info">
                                <span className="metric-label">Model Architecture</span>
                                <h3 className="metric-value">{metadata ? (metadata.model_type || "DistilBERT") : "--"}</h3>
                            </div>
                        </div>

                        {/* Training Dataset Card */}
                        <div className="metric-card">
                            <div className="metric-icon"><i className="fa-solid fa-database"></i></div>
                            <div className="metric-info">
                                <span className="metric-label">Training Dataset</span>
                                <h3 className="metric-value">{metadata ? (metadata.dataset_train || "WELFake Dataset") : "--"}</h3>
                            </div>
                        </div>

                        {/* Testing Dataset Card */}
                        <div className="metric-card">
                            <div className="metric-icon"><i className="fa-solid fa-vial"></i></div>
                            <div className="metric-info">
                                <span className="metric-label">Testing Dataset</span>
                                <h3 className="metric-value">{metadata ? (metadata.dataset_test || "ISOT Dataset") : "--"}</h3>
                            </div>
                        </div>

                        {/* Samples Card */}
                        <div className="metric-card">
                            <div className="metric-icon"><i className="fa-solid fa-list-check"></i></div>
                            <div className="metric-info">
                                <span className="metric-label">Training Size</span>
                                <h3 className="metric-value">
                                    {metadata && metadata.num_train_samples ? metadata.num_train_samples.toLocaleString() + " Articles" : "--"}
                                </h3>
                            </div>
                        </div>
                    </div>
                </section>
            </main>

            {/* Footer */}
            <footer className="footer">
                <p>Model Architecture: Fine-tuned DistilBERT Transformer | Training Set: WELFake (78K Articles) | Testing Set: ISOT Dataset (44K Articles)</p>
                <p className="copyright">&copy; 2026 Arkaprava Roy</p>
            </footer>
        </div>
    );
}

export default App;
