# prepare_data.py
# This script prepares the WELFake (training) and ISOT (testing) datasets for the model.

import os
import pandas as pd

def prepare_data():
    data_dir = "data"
    welfake_csv = os.path.join(data_dir, "WELFake_Dataset.csv")
    isot_true_csv = os.path.join(data_dir, "True.csv")
    isot_fake_csv = os.path.join(data_dir, "Fake.csv")

    train_output = os.path.join(data_dir, "train_news.csv")
    test_output = os.path.join(data_dir, "test_news.csv")

    errors = []
    if not os.path.exists(welfake_csv):
        errors.append(f"Missing training dataset: '{welfake_csv}'\nDownload from: https://www.kaggle.com/datasets/studymart/welfake-dataset-for-fake-news")
    if not os.path.exists(isot_true_csv) or not os.path.exists(isot_fake_csv):
        errors.append(f"Missing testing dataset files: '{isot_true_csv}' or '{isot_fake_csv}'\nDownload from: https://www.kaggle.com/datasets/clmentbisaillon/fake-and-real-news-dataset")

    if errors:
        print("\n" + "="*80)
        print("ERROR: Missing Dataset Files!")
        for err in errors:
            print(f"- {err}")
        print("\nTIP: You can run the mock data generator script to test the pipeline immediately:")
        print("     python generate_mock_data.py")
        print("="*80 + "\n")
        return

    # 1. Prepare WELFake Dataset (Training)
    print("Step 1: Preparing WELFake Dataset (Training)...")
    df_welfake = pd.read_csv(welfake_csv)
    print(f"-> Loaded {len(df_welfake):,} raw rows from WELFake_Dataset.csv")

    # Clean nulls
    df_welfake = df_welfake.dropna(subset=["text", "label"])
    
    # Combined title and text
    df_welfake["text"] = df_welfake["title"].fillna("") + " " + df_welfake["text"]
    
    # Format labels (ensure they are integers)
    df_welfake["label"] = df_welfake["label"].astype(int)

    # Filter columns and shuffle
    df_welfake_cleaned = df_welfake[["text", "label"]]
    
    # Drop duplicates to prevent data leakage and redundancy
    df_welfake_cleaned = df_welfake_cleaned.drop_duplicates(subset=["text"])
    df_welfake_shuffled = df_welfake_cleaned.sample(frac=1, random_state=42).reset_index(drop=True)
    
    print(f"-> Cleaned and deduplicated WELFake dataset: {len(df_welfake_shuffled):,} rows.")
    df_welfake_shuffled.to_csv(train_output, index=False)
    print(f"-> Saved training dataset to {train_output}\n")

    # 2. Prepare ISOT Dataset (Testing)
    print("Step 2: Preparing ISOT Fake and Real News Dataset (Testing)...")
    df_true = pd.read_csv(isot_true_csv)
    df_fake = pd.read_csv(isot_fake_csv)
    print(f"-> Loaded {len(df_true):,} true news and {len(df_fake):,} fake news rows from ISOT.")

    df_true["label"] = 1
    df_fake["label"] = 0

    df_isot = pd.concat([df_fake, df_true], ignore_index=True)
    df_isot = df_isot.dropna(subset=["text"])
    df_isot["text"] = df_isot["title"].fillna("") + " " + df_isot["text"]
    
    df_isot_cleaned = df_isot[["text", "label"]]
    df_isot_cleaned = df_isot_cleaned.drop_duplicates(subset=["text"])
    df_isot_shuffled = df_isot_cleaned.sample(frac=1, random_state=42).reset_index(drop=True)

    print(f"-> Cleaned and deduplicated ISOT dataset: {len(df_isot_shuffled):,} rows.")
    df_isot_shuffled.to_csv(test_output, index=False)
    print(f"-> Saved testing dataset to {test_output}\n")

    print("Success! Data preparation completed successfully.")
    print(f"Train data: {train_output} ({len(df_welfake_shuffled):,} rows)")
    print(f"Test data:  {test_output} ({len(df_isot_shuffled):,} rows)")

if __name__ == "__main__":
    prepare_data()
