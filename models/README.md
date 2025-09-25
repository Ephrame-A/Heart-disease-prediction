# Models Directory

This directory contains the machine learning model artifacts and related files for the HeartCare AI prediction system.

## Files

- **`model_pipeline.joblib`**: Main trained model pipeline (SGDClassifier with preprocessing)
- **`training_meta.json`**: Model training metadata and performance metrics
- **`archive/`**: Previous model versions for rollback capabilities

## Model Information

- **Algorithm**: Stochastic Gradient Descent (SGD) Classifier
- **Features**: 18 total (17 binary health indicators + age)
- **Training Method**: Incremental learning with partial_fit
- **Performance Metric**: AUC (Area Under Curve)
- **Update Frequency**: Daily automated retraining (production mode)

## Model Versioning

Models are automatically versioned and archived during retraining:
- Active model: `model_pipeline.joblib`
- Archive format: `model_YYYYMMDD_HHMMSS.joblib`
- Metadata tracking: `training_meta.json`

## Usage

```python
from joblib import load
import pandas as pd

# Load the trained model
model = load('model_pipeline.joblib')

# Make predictions
data = pd.DataFrame([your_data])
probability = model.predict_proba(data)[0, 1]
```
