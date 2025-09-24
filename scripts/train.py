import os
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import log_loss, brier_score_loss, roc_auc_score, accuracy_score
from sklearn.calibration import CalibratedClassifierCV
from joblib import dump

from pathlib import Path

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
        ('classifier', RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1))
    ])

    # Calibrate classifier probabilities using sigmoid (Platt) calibration
    calibrated = CalibratedClassifierCV(base_pipeline, cv=3, method='sigmoid')

    return calibrated


def train_rows(path, start_row: int, end_row: int):
    """Train on rows [start_row, end_row) (0-based indexing).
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

    pipeline = build_pipeline(age_feature, binary_features)

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.15, random_state=42, stratify=y)

    print('Training calibrated classifier on', X_train.shape[0], 'rows')
    pipeline.fit(X_train, y_train)

    probs = pipeline.predict_proba(X_val)[:, 1]
    preds = (probs >= 0.5).astype(int)

    ll = float(log_loss(y_val, probs))
    brier = float(brier_score_loss(y_val, probs))
    auc = float(roc_auc_score(y_val, probs))
    acc = float(accuracy_score(y_val, preds))

    metrics = {'log_loss': ll, 'brier': brier, 'auc': auc, 'acc': acc, 'trained_rows': int(len(X_train))}

    return pipeline, metrics


def main():
    # default: first 10k rows (0..10000)
    pipeline, metrics = train_rows(DATA_PATH, 0, 10000)
    print('Validation metrics:', metrics)
    os.makedirs(os.path.dirname(MODEL_OUT), exist_ok=True)
    dump(pipeline, MODEL_OUT)
    print('Saved calibrated classifier pipeline to', MODEL_OUT)


if __name__ == '__main__':
    main()

