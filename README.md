# Heart Disease Predictor

Minimal Django project to build a heart disease prediction model with automated daily retraining.

## Overview

This app predicts heart disease risk based on patient features. It includes a web interface for predictions and automated retraining to keep the model updated with new patient data.

The retraining simulates processing new incoming patient records daily by segmenting the dataset into 10,000-row chunks, assuming each chunk represents a day's worth of new data. This avoids the need for live data streams or APIs, using the static dataset as a proxy for continuous data inflow.

## Quick Start (Local Development)

1. Create a virtualenv and activate it.
2. Install dependencies: `pip install -r requirements.txt`.
3. Run migrations: `python manage.py migrate`.
4. Train initial model: `python scripts/train.py` (trains on first 10,000 rows).
5. Start server: `python manage.py runserver`.

## Docker + Celery (Recommended for Automated Retraining)

This project includes Docker Compose to run Redis (broker), the Django web app, a Celery worker, and Celery Beat for scheduling daily retraining.

Build and start services:

```bash
docker compose up --build
```

Run migrations and create a superuser (in a separate shell):

```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Trigger retraining manually:

```bash
docker compose exec web python manage.py shell
>>> from predictor.tasks import retrain_incremental
>>> retrain_incremental.delay(10000)
```

## Retraining Details

- **Incremental Learning**: The model updates incrementally using `partial_fit` on new data segments (e.g., next 10,000 rows as "new patient data"). It doesn't retrain from scratch— it builds on the existing model for efficiency.
- **Daily Simulation**: Retraining runs every 50 minutes (for testing; configurable in `settings.py`). It processes the next 10,000 rows as new data, updating the model in place.
- **Model Acceptance**: Only updates are accepted if the AUC improves or stays the same; worse updates are discarded.
- **Tracking**: Uses `models/training_meta.json` to track progress and history.
- **Artifacts**: Active model saved to `models/model_pipeline.joblib`; failed updates are not saved.

## Notes

- For production, consider Postgres instead of SQLite and cloud storage (e.g., S3) for model artifacts.
- The dataset is static, but retraining treats segments as new daily data to demonstrate incremental learning.

