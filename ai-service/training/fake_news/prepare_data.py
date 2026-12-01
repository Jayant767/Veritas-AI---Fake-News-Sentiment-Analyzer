"""Prepare the ISOT Fake News dataset for a baseline experiment.

Expected input files in data/raw/: Fake.csv and True.csv.
The dataset is labelled at article level; its labels are not independent fact checks.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"


def main() -> None:
    fake_path, true_path = RAW / "Fake.csv", RAW / "True.csv"
    if not fake_path.exists() or not true_path.exists():
        raise FileNotFoundError(
            "Place the ISOT files Fake.csv and True.csv in ai-service/data/raw/. "
            "Do not rename their columns; expected columns include title and text."
        )

    fake = pd.read_csv(fake_path)
    true = pd.read_csv(true_path)
    for frame, label in ((fake, 1), (true, 0)):
        for col in ("title", "text"):
            if col not in frame.columns:
                raise ValueError(f"Expected column '{col}' in ISOT CSV")
        frame["label"] = label

    data = pd.concat([fake, true], ignore_index=True)
    data["title"] = data["title"].fillna("").astype(str)
    data["text"] = data["text"].fillna("").astype(str)
    data["content"] = (data["title"].str.strip() + " . " + data["text"].str.strip()).str.strip()
    data = data[data["content"].str.len() >= 40]
    data["dedupe_key"] = data["content"].str.lower().str.replace(r"\s+", " ", regex=True)
    data = data.drop_duplicates("dedupe_key").drop(columns="dedupe_key")
    data = data[["title", "text", "content", "label"]].sample(frac=1, random_state=42)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    output = PROCESSED / "isot_clean.csv"
    data.to_csv(output, index=False)
    print(f"Saved {len(data):,} deduplicated articles to {output}")
    print("Label counts (1=fake dataset label, 0=true dataset label):")
    print(data["label"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
