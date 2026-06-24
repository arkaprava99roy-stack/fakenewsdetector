# 🔍 Transformer-Based Fake News Detector Web App

An end-to-end Deep Learning web application designed to analyze news articles and detect whether they are real or fake using a **fine-tuned DistilBERT Transformer** model. 

Built as a benchmark-grade project for hackathons and academic submissions, it is trained on the **WELFake dataset** and evaluated on the **ISOT dataset (Fake and Real News Dataset)**.

---

## 📌 Problem Statement

In the modern digital era, misinformation spreads at lightning speed across social media and digital platforms. Fabricated stories, propaganda, and fake news disguised as legitimate journalism can influence election outcomes, polarize communities, and create public health risks.

Automating the detection of misinformation using state-of-the-art Natural Language Processing (NLP) is a vital tool for media verification. While traditional machine learning methods (like TF-IDF + Logistic Regression) are fast, they lack contextual word comprehension. This project uses **Transformers** to capture semantic context and sentence structure, yielding significantly higher verification accuracy.

---

## 🛠️ Architecture & Expected Performance

Different approaches to fake news detection provide varying degrees of accuracy. The table below highlights typical benchmarks for this classification task:

| Model Architecture | Expected Accuracy | Pros | Cons |
| :--- | :--- | :--- | :--- |
| **TF-IDF + Logistic Regression** | **92% - 96%** | Blazing fast, low CPU/RAM overhead | Ignores word order and semantic context |
| **LSTM (RNN)** | **95% - 97%** | Learns sequential dependency | Slow training, prone to vanishing gradients |
| **DistilBERT (Fine-Tuned)** | **97% - 99%** | **State-of-the-art semantic reasoning** | Computationally heavy (GPU recommended) |

### Why DistilBERT?
For this project, we select **DistilBERT** (`distilbert-base-uncased`), which is a distilled version of Google's BERT. It is **40% smaller and 60% faster** than standard BERT-base while retaining **97%+** of its language understanding capabilities, making it ideal for standard computer CPUs and typical training environments.

---

## 📊 Datasets Used

This project trains and tests on two distinct datasets to prove generalization capability:
1. **Training Dataset:** **WELFake Dataset** (from Kaggle, containing **78,098** news articles pooled from four distinct sources: McIntire, Reuters, BuzzFeed Political, and Kaggle).
2. **Testing Dataset:** **ISOT Fake and Real News Dataset** (consisting of **44,898** real-world articles, with real news from Reuters and fake news from various unverified online sources).

*Note: Since both datasets are processed, duplicates and null entries are removed during the preparation phase to avoid artificial score inflation.*

---

## 💻 How to Run Locally

Follow these step-by-step instructions to set up and run the project.

### Step 1: Open Your Terminal & Navigate to the Project Folder
```bash
cd fake-news-detector
```

### Step 2: Download the Datasets from Kaggle
1. **WELFake Dataset**: Download [WELFake Dataset on Kaggle](https://www.kaggle.com/datasets/studymart/welfake-dataset-for-fake-news) and extract `WELFake_Dataset.csv` into the `data/` folder.
2. **ISOT Dataset**: Download [Fake and Real News Dataset on Kaggle](https://www.kaggle.com/datasets/clmentbisaillon/fake-and-real-news-dataset) and extract `True.csv` and `Fake.csv` into the `data/` folder.

> [!TIP]
> **Don't want to download large files right now?**
> Run `python generate_mock_data.py` to create mock dataset files instantly in the `data/` folder for pipeline verification.

### Step 3: Install Required Dependencies
Ensure PyTorch and Transformers are installed:
```bash
pip install -r requirements.txt
```

### Step 4: Run Data Preparation
Run the script to preprocess the raw files, clean nulls, concatenate titles and body text, and save the formatted training and testing sets:
```bash
python prepare_data.py
```
*(This produces `data/train_news.csv` and `data/test_news.csv`.)*

### Step 5: Fine-Tune the Transformer Model
Run the training script to load DistilBERT and fine-tune it:
```bash
python train.py
```

#### Training Configuration & CLI Arguments:
To prevent local computer lockups when a GPU is not present, `train.py` automatically detects your hardware. 
* **CPU Mode (Default):** Trains on a subset of the dataset (1,000 train samples / 500 test samples) so you can verify that the code, PyTorch layers, and evaluation run quickly in under 5 minutes.
* **GPU/Full Mode:** If CUDA is available, or if you run with the `--full` argument, it will train on the entire 78K WELFake dataset and test on the 44K ISOT dataset:
  ```bash
  python train.py --full
  ```
* **Custom Subsets:** You can specify precise sample counts for custom runs:
  ```bash
  python train.py --train_samples 5000 --test_samples 2000 --epochs 3 --batch_size 8
  ```
*(This saves tokenizer configs, model weights, and `metadata.json` in the `model/` folder.)*

### Step 6: Launch the Web Application

You can run this project in two modes:

#### Option A: Local Development Mode (Recommended for testing changes)
This runs a React development server with hot-reloading on port `5173` and proxies API requests to Flask on port `5000`:
1. Start the Flask API backend server:
   ```bash
   python app.py
   ```
2. Open a separate terminal, navigate to the `frontend/` folder, and start the React Vite server:
   ```bash
   cd frontend
   npm run dev
   ```
3. Open your browser and navigate to **`http://localhost:5173`** to interact with the website!

#### Option B: Production Server Mode (Single Server)
This compiles the React app into static files served directly by Flask on port `5000`:
1. Build the React production assets:
   ```bash
   cd frontend
   npm run build
   ```
2. Start the Flask server:
   ```bash
   cd ..
   python app.py
   ```
3. Open your browser and navigate to **`http://localhost:5000`** to interact with the website!

---

## ☁️ Deployment Guidelines

For hackathons and college showcases, you can deploy the Flask + React Web App:
1. **GitHub Upload:** Push your code, including the `frontend/` source folders, but excluding `node_modules/`, the massive CSV files in `data/`, and model weights in `model/`.
2. **Pre-Trained Model Storage:** Since Hugging Face weights are too large for GitHub, you can upload your trained model folder to a repository release or Git LFS. Alternatively, you can configure your deployment script to fetch your pre-trained weights from Hugging Face Hub if you upload them there.
3. **Cloud Hosting (Render / Heroku / AWS):** 
   - Configure a build command to compile the React code during deployment: `cd frontend && npm install && npm run build`.
   - Start the python server: `gunicorn app:app` or `python app.py`. Flask will serve the compiled React site from `frontend/dist/` automatically.


