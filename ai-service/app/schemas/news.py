from pydantic import BaseModel, Field


class NewsPredictionRequest(BaseModel):
    text: str = Field(min_length=40, max_length=30000)


class NewsPredictionResponse(BaseModel):
    success: bool
    model_loaded: bool
    dataset_label_prediction: str | None = None
    score_for_fake_dataset_label: float | None = None
    interpretation: str
    model_version: str = "tfidf-logreg-isot-v1"
