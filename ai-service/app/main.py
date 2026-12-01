from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from app.schemas.news import NewsPredictionRequest
from app.services.news_model import load_model, predict

app = FastAPI(
    title="Veritas AI Service",
    description="NLP inference service for Veritas AI.",
    version="1.1.0",
)


@app.on_event("startup")
def startup_event():
    load_model()


@app.get("/health")
def health():
    model_loaded = load_model() is not None
    return {
        "success": True,
        "service": "veritas-ai-service",
        "status": "healthy",
        "fake_news_baseline_loaded": model_loaded,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/")
def root():
    return {"message": "Veritas AI service is running", "docs": "/docs"}


@app.post("/ai/v1/news/predict")
def predict_news(request: NewsPredictionRequest):
    try:
        result = predict(request.text)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {
        "success": True,
        "model_loaded": True,
        "dataset_label_prediction": result["label"],
        "score_for_fake_dataset_label": round(result["score"], 4),
        "interpretation": (
            "This is a prediction of the ISOT dataset label, not a factual verdict. "
            "It must not be presented as proof that the article is true or false."
        ),
        "model_version": "tfidf-logreg-isot-v1",
    }
