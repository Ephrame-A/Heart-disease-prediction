# Heart Disease Predictor

Minimal Django project to build a heart disease prediction model.

Quick start:

1. Create a virtualenv and activate it.
2. Install dependencies: `pip install -r requirements.txt`.
3. Run migrations: `python manage.py migrate`.
4. Start server: `python manage.py runserver`.

Docker + Celery (recommended for scheduled retraining)
---------------------------------------------------

This project includes Docker Compose configuration to run Redis (broker), the Django web app, a Celery worker, and Celery Beat for scheduling retraining.

Build and start services:

```bash
docker compose up --build
```

Run migrations and create a superuser (in a separate shell):

```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Trigger retraining (manual):

```bash
docker compose exec web python manage.py shell
>>> from predictor.tasks import retrain_incremental
>>> retrain_incremental.delay(10000)
```

Notes
-----
- Incremental retraining uses `models/training_meta.json` to track the last used row. The Celery Beat schedule runs daily at 03:00 UTC (see `heart_disease_project/settings.py`).
- Model artifacts are saved to `models/model_pipeline.joblib`.
- For production, consider using Postgres instead of SQLite and S3 or a named volume for model artifact storage.

