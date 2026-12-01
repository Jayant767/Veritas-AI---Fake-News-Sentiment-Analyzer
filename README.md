# Veritas AI — Combined Project (Phases 1–3)

A JavaScript-first full-stack project for exploring fake-news dataset-label classification and customer sentiment analysis.

## What's included

### Phase 1 — Foundation
- React + Vite frontend workspace
- Node.js + Express API
- Python + FastAPI AI service
- MongoDB and Redis Docker Compose configuration
- Environment-variable example and project structure

### Phase 2 — Frontend prototype
- Dark responsive React dashboard
- Overview, news analyzer, sentiment analyzer, bulk analysis, history, reports and settings screens
- Demo login/register interface
- Vanilla CSS (no Tailwind or Bootstrap)
- Recharts visualizations and Lucide icons

### Phase 3 — Fake-news ML baseline
- ISOT CSV preparation and deduplication
- TF-IDF word + character features with Logistic Regression
- Evaluation metrics, JSON report and confusion-matrix image
- Saved model loading in FastAPI
- `POST /ai/v1/news/predict` endpoint

## Important limitations

This is a combined starter implementation of the three development phases, not a finished production system. The frontend's news and sentiment screens still use clearly labelled local demo logic; the trained news model endpoint is available separately and is not yet wired into the frontend. Sentiment transformer training, evidence retrieval/fact-checking, URL extraction, persistent authentication, CSV batch processing and PDF report generation are not implemented yet.

The ISOT model predicts labels learned from the ISOT dataset. It does **not** establish whether a real-world article is true or false. Do not present its output as a factual verdict. The dataset, trained model file and generated reports are not bundled; download the dataset and train locally.

## Requirements

- Windows 10/11, macOS or Linux
- Node.js 20 LTS or newer (includes npm)
- Python 3.11 (recommended)
- Git (optional but recommended)
- Docker Desktop (optional; easiest way to run MongoDB/Redis)

## Run from zero — Windows PowerShell

### 1. Extract and open

Extract the ZIP. In VS Code, open the extracted `veritas-ai` folder (the folder containing this README).

### 2. Install JavaScript dependencies

Open a terminal at the project root:

```powershell
node --version
npm --version
npm install
```

### 3. Configure environment

```powershell
Copy-Item .env.example .env
```

The default MongoDB URI expects the local Docker database described below. If you use MongoDB Atlas instead, replace `MONGODB_URI` in `.env` with your Atlas connection string. The API can start without MongoDB, but database-backed features are not implemented in this prototype.

### 4. Start MongoDB and Redis (optional)

Install and open Docker Desktop, then run from the project root:

```powershell
docker compose up -d mongodb redis
```

Check containers:

```powershell
docker compose ps
```

### 5. Set up the Python AI service

Open a **second terminal** at the project root:

```powershell
cd ai-service
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in that terminal and retry activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 6. Download and prepare the ISOT dataset

Download the ISOT Fake News dataset from the dataset page:

https://www.uvic.ca/engineering/ece/isot/datasets/

Place the two CSV files exactly here:

```text
ai-service/data/raw/Fake.csv
ai-service/data/raw/True.csv
```

Return to the `ai-service` terminal (it should still be inside `ai-service`) and run:

```powershell
python training/fake_news/prepare_data.py
python training/fake_news/train_baseline.py
```

This creates:
- `data/processed/isot_clean.csv`
- `artifacts/fake_news_baseline.joblib`
- `reports/baseline_metrics.json`
- `reports/confusion_matrix.png`

Training time depends on your CPU and dataset. Keep the terminal open.

### 7. Start the AI service

Still inside `ai-service`:

```powershell
uvicorn app.main:app --reload --port 8000
```

Check:
- Health: http://localhost:8000/health
- Interactive API docs: http://localhost:8000/docs

### 8. Start the frontend and Node API

Open a **third terminal** at the project root (not inside `ai-service`):

```powershell
npm run dev
```

Open the frontend:

http://localhost:5173

Other local endpoints:
- Node API health: http://localhost:5000/api/v1/health
- Combined service status: http://localhost:5000/api/v1/system/status
- AI health: http://localhost:8000/health
- AI API docs: http://localhost:8000/docs

### 9. Test the trained model directly

In PowerShell, use:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://localhost:8000/ai/v1/news/predict `
  -ContentType 'application/json' `
  -Body '{"text":"Paste a sufficiently long news article here for a model prediction."}'
```

The response identifies the predicted ISOT dataset label and its model score. It is not a real-world truth assessment.

## Run from zero — macOS/Linux

From the extracted project root:

```bash
npm install
cp .env.example .env
docker compose up -d mongodb redis  # optional
cd ai-service
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Download ISOT `Fake.csv` and `True.csv` into `ai-service/data/raw/`, then:

```bash
python training/fake_news/prepare_data.py
python training/fake_news/train_baseline.py
uvicorn app.main:app --reload --port 8000
```

In a separate terminal at the project root:

```bash
npm run dev
```

Visit http://localhost:5173.

## Useful npm commands

Run both React and Express in development mode:

```bash
npm run dev
```

Run only the frontend:

```bash
npm run dev:client
```

Run only the Node API:

```bash
npm run dev:server
```

Build the frontend:

```bash
npm run build --workspace client
```

## Troubleshooting

- **Port already in use:** stop the other process or change the relevant port in the config.
- **AI health says model not loaded:** verify that `artifacts/fake_news_baseline.joblib` exists; rerun the two training scripts.
- **Dataset file not found:** check exact folder and filenames: `ai-service/data/raw/Fake.csv` and `True.csv`.
- **Python package installation fails:** use Python 3.11 in a fresh virtual environment and update pip.
- **Docker command fails:** ensure Docker Desktop is installed and running; Docker is optional if you configure MongoDB Atlas.
- **Frontend shows API unavailable:** make sure the Node server is running with `npm run dev` from the root.

## Repository map

```text
veritas-ai/
├── client/                 # React + Vite + vanilla CSS
├── server/                 # Node.js + Express API
├── ai-service/             # FastAPI + ML training/inference
│   ├── app/                # FastAPI application and model loader
│   ├── training/fake_news/ # Dataset preparation and baseline training
│   ├── data/raw/           # Put downloaded ISOT CSV files here
│   ├── data/processed/     # Generated cleaned dataset
│   ├── artifacts/          # Generated trained model
│   └── reports/            # Generated evaluation outputs
├── docker-compose.yml
├── .env.example
└── package.json
```
