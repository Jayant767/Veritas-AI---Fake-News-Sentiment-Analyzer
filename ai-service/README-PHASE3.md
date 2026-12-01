# Phase 3 — Fake News Detection Baseline

## Scope
This phase creates a reproducible TF-IDF + Logistic Regression baseline using the ISOT Fake News dataset. It is a dataset-label classifier, not a fact-checking system.

## 1. Get the dataset
Download the ISOT dataset from the University of Victoria dataset page:
https://www.uvic.ca/engineering/ece/isot/datasets/

Place the original files here:
- `data/raw/Fake.csv`
- `data/raw/True.csv`

Do not commit the raw dataset unless its license permits redistribution.

## 2. Install dependencies
From `ai-service/`:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Prepare data and train
Run these commands from `ai-service/`:

```powershell
python training/fake_news/prepare_data.py
python training/fake_news/train_baseline.py
```

Expected outputs:
- `data/processed/isot_clean.csv`
- `artifacts/fake_news_baseline.joblib`
- `reports/baseline_metrics.json`
- `reports/confusion_matrix.png`

## 4. Start the AI API
From the `ai-service/` directory:

```powershell
uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000/docs` for interactive API documentation.

## 5. Test prediction
```powershell
Invoke-RestMethod -Method Post `
  -Uri http://localhost:8000/ai/v1/news/predict `
  -ContentType 'application/json' `
  -Body '{"text":"Paste at least forty characters of article text here for a model prediction."}'
```

## Important evaluation limitations
- ISOT labels are dataset annotations, not independently verified truth.
- Random splits can leak source, topic, time-period and writing-style signals.
- Deduplication is performed before splitting, but this does not remove all leakage.
- Treat the output as an experimental dataset-label prediction only.
- Before making real-world claims, add publisher/time-held-out tests, external datasets, calibration and human-reviewed evidence retrieval.
