import os
import json
from celery import shared_task
from pathlib import Path
from joblib import dump
from datetime import datetime
import shutil
from scripts import train as train_module

BASE_DIR = Path(__file__).resolve().parents[1]
META_PATH = BASE_DIR / 'models' / 'training_meta.json'
MODEL_OUT = BASE_DIR / 'models' / 'model_pipeline.joblib'
MODEL_ARCHIVE_DIR = BASE_DIR / 'models' / 'archive'

def read_meta():
    if not META_PATH.exists():
        return {'last_row': 0}
    return json.loads(META_PATH.read_text())

def write_meta(m):
    META_PATH.parent.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(m))

@shared_task(bind=True)
def retrain_incremental(self, rows_per_run=10000):
    """Simulate daily incremental learning on new incoming patient data.

    Loads the existing model and updates it incrementally using partial_fit on the next segment of the dataset.
    Assumes the dataset represents a continuous stream of patient records.
    Accepts the update only if AUC improves or equals the previous; otherwise, discards it.
    Updates metadata to track progress and history.
    """
    meta = read_meta()
    start = int(meta.get('last_row', 0))
    end = start + int(rows_per_run)
    data_path = str(BASE_DIR / 'data' / 'raw' / 'heart_disease_risk_dataset_earlymed.csv')
    existing_model = MODEL_OUT if MODEL_OUT.exists() else None
    pipeline, metrics = train_module.train_rows(data_path, start, end, existing_model)
    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    MODEL_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    candidate_name = f'model_pipeline.{ts}.joblib'
    candidate_path = MODEL_OUT.parent / candidate_name
    dump(pipeline, str(candidate_path))
    last_accepted = meta.get('last_accepted')
    accept = True
    reason = 'no previous model'

    metric_key = 'auc'
    tolerance = 0.0
    if last_accepted and 'metrics' in last_accepted:
        prev = last_accepted['metrics']
        prev_val = float(prev.get(metric_key, 0.0))
        new_val = float(metrics.get(metric_key, 0.0))
        if new_val + 1e-12 >= prev_val - tolerance:
            accept = True
            reason = f'new {metric_key} {new_val} >= prev {prev_val}'
        else:
            accept = False
            reason = f'new {metric_key} {new_val} < prev {prev_val}'
    if accept:
        tmp_target = MODEL_OUT.with_suffix('.tmp')
        try:
            if tmp_target.exists():
                tmp_target.unlink()
            shutil.move(str(candidate_path), str(tmp_target))
            os.replace(str(tmp_target), str(MODEL_OUT))
            accepted_filename = MODEL_OUT.name
        except Exception:
            shutil.copy2(str(candidate_path), str(MODEL_OUT))
            accepted_filename = MODEL_OUT.name
        meta['last_accepted'] = {'metrics': metrics, 'model': accepted_filename, 'ts': ts}
    else:
        archived = MODEL_ARCHIVE_DIR / candidate_name
        shutil.move(str(candidate_path), str(archived))
        accepted_filename = None
    entry = {'start': start, 'end': end, 'metrics': metrics, 'accepted': accept, 'reason': reason, 'model': accepted_filename}
    meta.setdefault('history', []).append(entry)
    meta['last_row'] = end
    write_meta(meta)
    return {'start': start, 'end': end, 'metrics': metrics, 'accepted': accept, 'reason': reason}
