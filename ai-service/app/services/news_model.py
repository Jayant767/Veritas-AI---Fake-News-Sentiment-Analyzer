from pathlib import Path
import joblib

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "artifacts" / "fake_news_baseline.joblib"
_model = None


def load_model():
    global _model
    if _model is None and MODEL_PATH.exists():
        _model = joblib.load(MODEL_PATH)
    return _model


def predict(text: str) -> dict:
    model = load_model()
    if model is None:
        raise RuntimeError("Model artifact not found. Train the baseline model first.")
    probabilities = model.predict_proba([text])[0]
    classes = list(model.classes_)
    fake_index = classes.index(1)
    score = float(probabilities[fake_index])
    label = "fake_dataset_label" if score >= 0.5 else "true_dataset_label"
    return {"label": label, "score": score}
