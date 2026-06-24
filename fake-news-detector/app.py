# app.py
# This is the Flask web server that handles serving the React website and executing DistilBERT predictions.

import os
import json
import torch
from flask import Flask, request, jsonify, send_from_directory
from transformers import AutoTokenizer, AutoModelForSequenceClassification

app = Flask(__name__, static_folder="frontend/dist", static_url_path="/")

# Constants
MODEL_DIR = "model"
METADATA_PATH = os.path.join(MODEL_DIR, "metadata.json")

# Global variables for model assets
tokenizer = None
model = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def load_model_assets():
    global tokenizer, model
    if os.path.exists(MODEL_DIR) and os.path.exists(os.path.join(MODEL_DIR, "config.json")):
        try:
            print(f"Loading tokenizer and model from '{MODEL_DIR}' on device: {device}...")
            tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
            model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
            model.to(device)
            model.eval()
            print("Model loaded successfully!")
            return True
        except Exception as e:
            print(f"Error loading model assets: {e}")
    else:
        print(f"Model config not found in '{MODEL_DIR}'. Running in setup mode (needs training).")
    return False

# Attempt to load model assets at startup
model_loaded = load_model_assets()

# Wildcard route to serve the built React files
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, "index.html")

@app.route("/api/metadata", methods=["GET"])
def get_metadata():
    model_is_ready = tokenizer is not None and model is not None
    
    # Try to dynamically load if not ready (in case user trained it while server is running)
    if not model_is_ready:
        model_is_ready = load_model_assets()
        
    if os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, "r") as f:
                metadata = json.load(f)
            return jsonify({
                "success": True,
                "model_loaded": model_is_ready,
                "metadata": metadata
            })
        except Exception as e:
            return jsonify({
                "success": False, 
                "error": f"Failed to load metadata file: {e}"
            })
    else:
        return jsonify({
            "success": True,
            "model_loaded": model_is_ready,
            "metadata": None
        })

@app.route("/api/analyze", methods=["POST"])
def analyze_article():
    global tokenizer, model
    
    # Reload model assets if they weren't loaded at startup
    if tokenizer is None or model is None:
        if not load_model_assets():
            return jsonify({
                "success": False,
                "error": "The DistilBERT model has not been trained yet. Please run data preparation and train.py first."
            }), 400
            
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({
            "success": False, 
            "error": "Request body must be JSON and contain a 'text' field."
        }), 400
        
    text = data["text"].strip()
    if not text:
        return jsonify({
            "success": False, 
            "error": "The article text cannot be empty."
        }), 400
        
    if len(text.split()) < 10:
        return jsonify({
            "success": False, 
            "error": "The article is too short. Please provide at least 10 words for accurate classification."
        }), 400

    try:
        # Tokenize the news article
        inputs = tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=256,
            return_tensors="pt"
        )
        
        # Move token tensors to device (CPU/GPU)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Perform PyTorch inference
        with torch.no_grad():
            outputs = model(**inputs)
            logits = outputs.logits
            probs = torch.softmax(logits, dim=1).cpu().numpy()[0]
            prediction = torch.argmax(logits, dim=1).item()
            
        confidence = float(probs[prediction]) * 100
        
        return jsonify({
            "success": True,
            "prediction": prediction,
            "prediction_label": "Real" if prediction == 1 else "Fake",
            "confidence": confidence,
            "probabilities": {
                "fake": float(probs[0]) * 100,
                "real": float(probs[1]) * 100
            }
        })
    except Exception as e:
        return jsonify({
            "success": False, 
            "error": f"An error occurred during inference: {str(e)}"
        }), 500

if __name__ == "__main__":
    # Serve locally on default port 5000
    app.run(debug=True, host="127.0.0.1", port=5000)
