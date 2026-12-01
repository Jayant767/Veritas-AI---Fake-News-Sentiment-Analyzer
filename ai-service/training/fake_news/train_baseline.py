"""Train and evaluate a TF-IDF + Logistic Regression baseline on ISOT."""
from pathlib import Path
import json
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support, classification_report,
    confusion_matrix, roc_auc_score,
)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed" / "isot_clean.csv"
ARTIFACTS = ROOT / "artifacts"
REPORTS = ROOT / "reports"


def main() -> None:
    if not DATA.exists():
        raise FileNotFoundError("Run prepare_data.py first")
    df = pd.read_csv(DATA).dropna(subset=["content", "label"])
    X = df["content"].astype(str)
    y = df["label"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    features = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=150_000,
                                 min_df=2, max_df=0.98, sublinear_tf=True,
                                 strip_accents="unicode")),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                 max_features=100_000, min_df=2,
                                 sublinear_tf=True)),
    ])
    model = Pipeline([
        ("features", features),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced",
                                           C=2.0, solver="liblinear")),
    ])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test, pred, average="binary", zero_division=0
    )
    metrics = {
        "dataset": "ISOT Fake News Dataset",
        "label_mapping": {"0": "true_dataset_label", "1": "fake_dataset_label"},
        "split": {"test_size": 0.2, "random_state": 42, "stratified": True},
        "n_samples": int(len(df)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision_fake": float(precision),
        "recall_fake": float(recall),
        "f1_fake": float(f1),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
        "classification_report": classification_report(
            y_test, pred, target_names=["true_dataset_label", "fake_dataset_label"],
            output_dict=True, zero_division=0
        ),
        "warning": "Dataset-label prediction is not real-world fact verification. Random split may overestimate generalization due to source/topic leakage.",
    }

    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, ARTIFACTS / "fake_news_baseline.joblib", compress=3)
    (REPORTS / "baseline_metrics.json").write_text(json.dumps(metrics, indent=2))

    cm = confusion_matrix(y_test, pred)
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=["True label", "Fake label"],
                yticklabels=["True label", "Fake label"])
    plt.xlabel("Predicted label")
    plt.ylabel("Actual label")
    plt.title("ISOT baseline — confusion matrix")
    plt.tight_layout()
    plt.savefig(REPORTS / "confusion_matrix.png", dpi=160)
    print(json.dumps({k: metrics[k] for k in ["n_samples", "accuracy", "precision_fake", "recall_fake", "f1_fake", "roc_auc"]}, indent=2))
    print(f"Model saved to {ARTIFACTS / 'fake_news_baseline.joblib'}")


if __name__ == "__main__":
    main()
