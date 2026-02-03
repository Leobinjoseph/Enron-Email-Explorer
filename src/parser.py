import os
import pandas as pd

INPUT_CSV = os.path.join(os.path.dirname(__file__), '..', 'data', 'emails.csv')
OUTPUT_CSV = os.path.join(os.path.dirname(__file__), '..', 'data', 'emails_clean.csv')

def is_valid(row):
    body = str(row.get("body", "")).strip()
    return body and len(body.split()) <= 500

def clean_csv():
    print(f"📥 Loading: {INPUT_CSV}")
    df = pd.read_csv(INPUT_CSV)

    # Standardize column names
    df.columns = [col.lower().strip() for col in df.columns]
    required = ['from', 'to', 'subject', 'date', 'body']
    df = df[[col for col in df.columns if col in required]]

    # Filter junk
    original_count = len(df)
    df = df[df.apply(is_valid, axis=1)].copy()
    cleaned_count = len(df)

    # Save cleaned version
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"✅ Cleaned: {cleaned_count} / {original_count} emails")
    print(f"📁 Saved cleaned data to: {OUTPUT_CSV}")

if __name__ == "__main__":
    clean_csv()

