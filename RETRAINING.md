Retraining and scheduling (Celery)
================================

Overview
--------
This project includes a Celery task to incrementally retrain the model on the next chunk of data (default 10,000 rows).

Files created
- `heart_disease_project/celery.py` — Celery app config.
- `predictor/tasks.py` — `retrain_incremental` task that trains on the next N rows and updates `models/training_meta.json`.
- `models/training_meta.json` — metadata file storing `last_row` and run history.

Requirements
------------
- Redis (or other broker) available. Quick start using Docker:

```bash
docker run -d --name redis -p 6379:6379 redis:7
```

Using Docker Compose (recommended)
---------------------------------
The included `docker-compose.yml` runs `redis`, the Django `web` service, a `worker`, and `beat`.

Build and start everything:

```bash
docker compose up --build
```

Run migrations and create a superuser (in a separate shell):

```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Trigger retraining via Django shell (inside the web container):

```bash
docker compose exec web python manage.py shell
>>> from predictor.tasks import retrain_incremental
>>> retrain_incremental.delay(10000)
```

Running Celery
--------------
1. Start Redis (if using Docker as above).
2. Run a worker:

```bash
# from project root
celery -A heart_disease_project worker -l info
```

3. Start the beat scheduler (to schedule periodic tasks):

```bash
celery -A heart_disease_project beat -l info
```

Trigger retraining manually from Django shell:

```python
from predictor.tasks import retrain_incremental
retrain_incremental.delay(10000)
```

Notes
-----
- The `scripts/train.py` exposes `train_rows(path, start, end)` used by the task.
- The task saves the trained pipeline to `models/model_pipeline.joblib` and updates `models/training_meta.json`.
