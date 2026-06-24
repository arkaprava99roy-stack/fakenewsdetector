# train.py
# This script fine-tunes a DistilBERT transformer model on the WELFake training set
# and evaluates it on the ISOT test set using PyTorch.

import os
import json
import argparse
import datetime
import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
from torch.optim import AdamW
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from tqdm import tqdm

# Define a custom Dataset class for PyTorch dataloading
class NewsDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_length=256):
        self.texts = list(texts)
        self.labels = list(labels)
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]
        
        # Tokenize the input text
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_tensors="pt"
        )
        
        return {
            "input_ids": encoding["input_ids"].squeeze(0),
            "attention_mask": encoding["attention_mask"].squeeze(0),
            "label": torch.tensor(label, dtype=torch.long)
        }

def train_model():
    # Setup command line arguments
    parser = argparse.ArgumentParser(description="Fine-tune DistilBERT on WELFake and test on ISOT.")
    parser.add_argument("--train_samples", type=int, default=None, help="Number of training samples to load.")
    parser.add_argument("--test_samples", type=int, default=None, help="Number of testing/evaluation samples to load.")
    parser.add_argument("--epochs", type=int, default=3, help="Number of training epochs.")
    parser.add_argument("--batch_size", type=int, default=None, help="Batch size for training and testing.")
    parser.add_argument("--lr", type=float, default=2e-5, help="Learning rate.")
    parser.add_argument("--max_length", type=int, default=256, help="Maximum sequence length.")
    parser.add_argument("--full", action="store_true", help="Train on the full datasets.")
    args = parser.parse_args()

    # Paths
    train_path = os.path.join("data", "train_news.csv")
    test_path = os.path.join("data", "test_news.csv")
    model_dir = "model"
    metadata_path = os.path.join(model_dir, "metadata.json")

    # Error checking if prepare_data was not run
    if not os.path.exists(train_path) or not os.path.exists(test_path):
        print("\n" + "="*80)
        print("ERROR: Prepared training or testing dataset not found!")
        print("Please run 'prepare_data.py' first to build the datasets:")
        print("python prepare_data.py")
        print("="*80 + "\n")
        return

    # Check device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"\nUsing device: {device}")
    if device.type == "cpu":
        print("[WARNING] CUDA GPU is not available. Fine-tuning a Transformer on CPU can be very slow.")
        
    # Determine sample sizes and batch size based on device and user input
    if args.full:
        train_samples = None
        test_samples = None
        batch_size = args.batch_size if args.batch_size else (16 if device.type == "cuda" else 4)
        print("[INFO] Mode: training on FULL dataset!")
    else:
        # Default sample size: if CPU, use 1000/500 to run quickly. If GPU, run on full or large subset.
        if device.type == "cuda":
            train_samples = args.train_samples if args.train_samples else None
            test_samples = args.test_samples if args.test_samples else None
            batch_size = args.batch_size if args.batch_size else 16
            print(f"Mode: training on GPU. Samples: {train_samples if train_samples else 'Full'} Train / {test_samples if test_samples else 'Full'} Test.")
        else:
            train_samples = args.train_samples if args.train_samples else 1000
            test_samples = args.test_samples if args.test_samples else 500
            batch_size = args.batch_size if args.batch_size else 4
            print(f"Mode: training on CPU (Subset Mode for speed).")
            print(f"-> Train samples: {train_samples}")
            print(f"-> Test samples: {test_samples}")
            print(f"-> Batch size: {batch_size}")
            print("\n[TIP] To train on the FULL dataset, run with: python train.py --full")
            print("      (Highly recommended to run --full on a GPU environment like Google Colab.)\n")

    # Load datasets
    print("Step 1: Loading prepared datasets...")
    df_train = pd.read_csv(train_path)
    df_test = pd.read_csv(test_path)

    # Fill NaNs
    df_train["text"] = df_train["text"].fillna("")
    df_test["text"] = df_test["text"].fillna("")

    # Apply limits if needed
    if train_samples and len(df_train) > train_samples:
        df_train = df_train.sample(n=train_samples, random_state=42).reset_index(drop=True)
    if test_samples and len(df_test) > test_samples:
        df_test = df_test.sample(n=test_samples, random_state=42).reset_index(drop=True)

    print(f"-> Training set size: {len(df_train):,}")
    print(f"-> Evaluation set size: {len(df_test):,}")

    # Load tokenizer and model
    print("\nStep 2: Loading pre-trained DistilBERT tokenizer and model...")
    tokenizer = DistilBertTokenizer.from_pretrained("distilbert-base-uncased")
    model = DistilBertForSequenceClassification.from_pretrained("distilbert-base-uncased", num_labels=2)
    model.to(device)

    # Create PyTorch datasets and data loaders
    print("Step 3: Creating PyTorch DataLoader instances...")
    train_dataset = NewsDataset(df_train["text"], df_train["label"], tokenizer, max_length=args.max_length)
    test_dataset = NewsDataset(df_test["text"], df_test["label"], tokenizer, max_length=args.max_length)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)

    # Optimizer
    optimizer = AdamW(model.parameters(), lr=args.lr)

    print(f"\nStep 4: Starting fine-tuning for {args.epochs} epochs...")
    best_accuracy = 0.0

    for epoch in range(1, args.epochs + 1):
        print(f"\n--- Epoch {epoch}/{args.epochs} ---")
        model.train()
        train_loss = 0.0
        
        # Use tqdm progress bar for batches
        progress_bar = tqdm(train_loader, desc=f"Training Epoch {epoch}")
        for batch in progress_bar:
            optimizer.zero_grad()
            
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["label"].to(device)
            
            outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
            loss = outputs.loss
            
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            progress_bar.set_postfix({"batch_loss": f"{loss.item():.4f}"})

        avg_train_loss = train_loss / len(train_loader)
        print(f"Average Training Loss: {avg_train_loss:.4f}")

        # Evaluation
        print(f"Evaluating on testing set (ISOT)...")
        model.eval()
        all_preds = []
        all_labels = []
        
        with torch.no_grad():
            for batch in tqdm(test_loader, desc="Evaluating"):
                input_ids = batch["input_ids"].to(device)
                attention_mask = batch["attention_mask"].to(device)
                labels = batch["label"].to(device)
                
                outputs = model(input_ids=input_ids, attention_mask=attention_mask)
                logits = outputs.logits
                preds = torch.argmax(logits, dim=1)
                
                all_preds.extend(preds.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())

        # Compute metrics
        accuracy = accuracy_score(all_labels, all_preds)
        precision, recall, f1, _ = precision_recall_fscore_support(all_labels, all_preds, average="binary")
        
        print(f"Accuracy: {accuracy * 100:.2f}%")
        print(f"Precision: {precision * 100:.2f}%")
        print(f"Recall: {recall * 100:.2f}%")
        print(f"F1-Score: {f1 * 100:.2f}%")

        # Save the model if it achieves better accuracy
        if accuracy >= best_accuracy:
            best_accuracy = accuracy
            print("[SUCCESS] New best model accuracy achieved! Saving model files...")
            os.makedirs(model_dir, exist_ok=True)
            model.save_pretrained(model_dir)
            tokenizer.save_pretrained(model_dir)
            
            # Save metadata
            metadata = {
                "model_type": "DistilBERT (Fine-tuned Transformer)",
                "dataset_train": "WELFake Dataset",
                "dataset_test": "ISOT Dataset",
                "num_train_samples": len(df_train),
                "num_test_samples": len(df_test),
                "epochs": args.epochs,
                "learning_rate": args.lr,
                "max_length": args.max_length,
                "accuracy": float(accuracy),
                "precision": float(precision),
                "recall": float(recall),
                "f1_score": float(f1),
                "trained_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=4)
            print(f"-> Tokenizer, model, and metadata saved to '{model_dir}/'")

    print("\nFine-tuning completed successfully!")
    print(f"Best test accuracy: {best_accuracy * 100:.2f}%")

if __name__ == "__main__":
    train_model()
