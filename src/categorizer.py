import os
import pandas as pd

INPUT_CSV = os.path.join(os.path.dirname(__file__), '..', 'data', 'emails_clean.csv')
OUTPUT_CSV = os.path.join(os.path.dirname(__file__), '..', 'data', 'emails_categorized.csv')

# Keyword rules for each category
CATEGORY_RULES = {
    "Legal / Regulation": ["ferc", "cpuc", "legal", "regulation", "compliance", "brief", "testimony"],
    "Meetings / Scheduling": ["meeting", "schedule", "calendar", "call", "zoom", "teams", "join", "invite"],
    "Trading / Markets": ["trading", "market", "price", "energy", "volume", "portfolio", "contract"],
    "Internal Communication": ["update", "internal", "memo", "team", "all hands", "announcement"],
    "Partnership / External": ["partner", "collaboration", "external", "client", "vendor", "proposal"],
    "HR / Personnel": ["job", "position", "hr", "resignation", "promotion", "hiring", "staffing"],
    "Marketing / PR": ["marketing", "brand", "media", "press", "newsletter", "ad", "campaign"],
    "Financial": ["invoice", "billing", "budget", "payment", "finance", "revenue", "loss"],
    "Forwarded / FYI": ["forwarded", "fyi", "see below", "see attached"]
}

def categorize_email(text):
    text = str(text).lower()
    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Uncategorized"

def categorize_all():
    print(f"📥 Loading: {INPUT_CSV}")
    df = pd.read_csv(INPUT_CSV)

    # Combine subject and body for analysis
    df["combined"] = df["subject"].fillna('') + " " + df["body"].fillna('')
    df["category"] = df["combined"].apply(categorize_email)

    # Drop helper column
    df.drop(columns=["combined"], inplace=True)

    df.to_csv(OUTPUT_CSV, index=False)
    print(f"✅ Categorized {len(df)} emails")
    print(f"📁 Saved to: {OUTPUT_CSV}")

if __name__ == "__main__":
    categorize_all()
