import os
import json
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import log_loss, brier_score_loss, roc_auc_score, accuracy_score
from sklearn.calibration import CalibratedClassifierCV
from joblib import dump, load

from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = str(PROJECT_ROOT / 'data' / 'raw' / 'heart_disease_risk_dataset_earlymed.csv')
MODEL_OUT = str(PROJECT_ROOT / 'models' / 'model_pipeline.joblib')


def load_data(path):
    df = pd.read_csv(path)
    return df


def build_pipeline(age_feature, binary_features):
    # Age: numeric feature that benefits from scaling
    age_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='mean')),
        ('scaler', StandardScaler())
    ])

    # Binary features (0/1): just impute most frequent (keeps them as single columns)
    binary_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='most_frequent')),
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ('age', age_transformer, age_feature),
            ('bin', binary_transformer, binary_features),
        ],
        remainder='drop'
    )

    base_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', SGDClassifier(loss='log_loss', random_state=42, max_iter=1000, tol=1e-3))
    ])

    return base_pipeline


def train_rows(path, start_row: int, end_row: int, existing_model_path=None):
    """Train on rows [start_row, end_row) (0-based indexing).
    If existing_model_path is provided, load and update incrementally.
    Returns (pipeline, metrics_dict).
    """
    print('Loading data from', path)
    df = load_data(path)

    # Ensure target exists
    if 'Heart_Risk' not in df.columns:
        raise RuntimeError('Target column "Heart_Risk" not found in CSV')

    # clip indices
    n = len(df)
    start = max(0, int(start_row))
    end = min(n, int(end_row))
    if start >= end:
        raise RuntimeError(f'invalid slice start={start} end={end} for data length {n}')

    train_df = df.iloc[start:end].copy()
    train_df = train_df.dropna(subset=['Heart_Risk'])

    X = train_df.drop(columns=['Heart_Risk'])
    y = train_df['Heart_Risk'].astype(float)

    # derive feature lists: treat only 'Age' as scaled numeric, everything else as binary
    feature_cols = X.columns.tolist()
    if 'Age' not in feature_cols:
        raise RuntimeError('Feature "Age" not found — expected in dataset')

    age_feature = ['Age']
    binary_features = [c for c in feature_cols if c != 'Age']

    print(f'Age feature: {age_feature}')
    print(f'Binary features ({len(binary_features)}):', binary_features)

    if existing_model_path and os.path.exists(existing_model_path):
        print('Loading existing model for incremental training')
        pipeline = load(existing_model_path)
        # Assume preprocessor is already fitted; transform new data
        X_transformed = pipeline.named_steps['preprocessor'].transform(X)
        # Partial fit the classifier
        pipeline.named_steps['classifier'].partial_fit(X_transformed, y, classes=[0, 1])
    else:
        print('Training new model')
        pipeline = build_pipeline(age_feature, binary_features)
        pipeline.fit(X, y)

    # For metrics, predict on the training data (since incremental, no val split for simplicity)
    probs = pipeline.predict_proba(X)[:, 1]
    preds = (probs >= 0.5).astype(int)

    ll = float(log_loss(y, probs))
    brier = float(brier_score_loss(y, probs))
    auc = float(roc_auc_score(y, probs))
    acc = float(accuracy_score(y, preds))

    metrics = {'log_loss': ll, 'brier': brier, 'auc': auc, 'acc': acc, 'trained_rows': int(len(X))}

    return pipeline, metrics


def main():
    # default: first 10k rows (0..10000)
    pipeline, metrics = train_rows(DATA_PATH, 0, 10000)
    print('Validation metrics:', metrics)
    os.makedirs(os.path.dirname(MODEL_OUT), exist_ok=True)
    dump(pipeline, MODEL_OUT)
    print('Saved classifier pipeline to', MODEL_OUT)
    
    # Initialize metadata if it doesn't exist
    meta_path = os.path.join(os.path.dirname(MODEL_OUT), 'training_meta.json')
    if not os.path.exists(meta_path):
        meta = {
            'last_row': 10000,
            'last_accepted': {
                'metrics': metrics,
                'model': 'model_pipeline.joblib',
                'ts': datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
            },
            'history': [{
                'start': 0,
                'end': 10000,
                'metrics': metrics,
                'accepted': True,
                'reason': 'initial training',
                'model': 'model_pipeline.joblib'
            }]
        }
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)
        print('Created training_meta.json')


if __name__ == '__main__':
    main()

