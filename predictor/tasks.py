import os
import json
from celery import shared_task
from pathlib import Path
from joblib import dump

# local imports for training function
from scripts import train as train_module

BASE_DIR = Path(__file__).resolve().parents[2]
META_PATH = BASE_DIR / 'models' / 'training_meta.json'
MODEL_OUT = BASE_DIR / 'models' / 'model_pipeline.joblib'


def read_meta():
    if not META_PATH.exists():
        return {'last_row': 0}
    return json.loads(META_PATH.read_text())


def write_meta(m):
    META_PATH.parent.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(m))


@shared_task(bind=True)
def retrain_incremental(self, rows_per_run=10000):
    """Retrain the model on the next `rows_per_run` rows not used previously.

    The task updates `models/training_meta.json` with the last used row index.
    """
    meta = read_meta()
    start = int(meta.get('last_row', 0))
    end = start + int(rows_per_run)

    data_path = str(BASE_DIR / 'data' / 'raw' / 'heart_disease_risk_dataset_earlymed.csv')

    # call training function exposed by scripts.train
    pipeline, metrics = train_module.train_rows(data_path, start, end)

    # save pipeline and update meta
    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    dump(pipeline, MODEL_OUT)

    meta['last_row'] = end
    meta.setdefault('history', []).append({'start': start, 'end': end, 'metrics': metrics})
    write_meta(meta)

    return {'start': start, 'end': end, 'metrics': metrics}
