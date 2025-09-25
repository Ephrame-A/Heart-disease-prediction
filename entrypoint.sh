#!/bin/bash

# Run database migrations
python manage.py migrate --noinput

# Collect static files
python manage.py collectstatic --noinput --clear

# Check if model exists, if not, train initial model
if [ ! -f models/model_pipeline.joblib ]; then
    echo "No model found, training initial model..."
    python scripts/train.py
fi

# Execute the main command (e.g., gunicorn)
exec "$@"